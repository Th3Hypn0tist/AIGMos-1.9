"""Isolated integration test of selected CodeRunner HTTPS Expose and LIB."""
import json
import socket
import ssl
import subprocess
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path
from tempfile import TemporaryDirectory
from development.coderunner.expose import initialize, compose, runner_names, SELECTIONS, flow, ROUTINE, DRAFT, EDITOR_ROUTINE
from system.library.adapters.lib import LibraryAdapter
from system.lib.contracts.errors import Error

PROFILE={"provider":"local","model":"fixture","digest":"a"*64,"num_ctx":24576,
         "max_tokens":1024,"timeout_seconds":10,"stream":False,"think":False,"view_thinking":False}

class Provider:
    def check_pin(self,profile): return True
    def invoke(self,request,deadline):
        task=request["input"]["TEXT"]
        evidence=request["input"]["DEFINITION"]
        if task=="Architecture task":
            assert evidence=="app.py: entry"
            value="# Architecture\nEntry: app.py"
        else:
            assert task in SELECTIONS and evidence=="Evidence for "+task
            value="Draft for "+task
        return {"request_id":request["request_id"],"model":"fixture","digest":"a"*64,
                "json":json.dumps(value)}

def main():
    with TemporaryDirectory() as tmp:
        base=Path(tmp);root=base/"instance";cert=base/"cert.pem";key=base/"key.pem"
        subprocess.run(["openssl","req","-x509","-newkey","rsa:2048","-nodes","-days","1",
                        "-subj","/CN=localhost","-addext","subjectAltName=IP:127.0.0.1",
                        "-keyout",str(key),"-out",str(cert)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0));port=sock.getsockname()[1]
        endpoint={"bind":"127.0.0.1","host":"127.0.0.1",
                  "port":port,"cert":str(cert),"key":str(key),"ollama_port":11434}
        policy=initialize(root,PROFILE,console_config=endpoint)
        docs={name:json.loads((root/"config"/(name+".json")).read_text())
              for name in ("exposes","coder")}
        token="fixture-token"
        boot=compose(root,PROFILE,Provider(),policy,token,endpoint,console_docs=docs)
        failure=[]
        finished=threading.Event()
        def client():
            try:
                context=ssl.create_default_context(cafile=str(cert))
                def call(path,value=None,auth=True):
                    headers={"Authorization":"Bearer "+token} if auth else {}
                    data=None
                    if value is not None:
                        data=json.dumps(value).encode();headers["Content-Type"]="application/json"
                    req=urllib.request.Request("https://127.0.0.1:"+str(port)+path, data, headers)
                    with urllib.request.urlopen(req,context=context,timeout=5) as response:
                        return response.status,response.read()
                page=call("/",auth=False)[1]
                assert all(('value="'+name+'"').encode() in page for name in SELECTIONS)
                assert call("/lib/webengine/webengine.js",auth=False)[0]==200
                try: call("/rest/status",auth=False)
                except urllib.error.HTTPError as error: assert error.code==401
                else: raise AssertionError("Missing credential accepted")
                assert call("/rest/task","Architecture task")[0]==204
                assert call("/rest/evidence","app.py: entry")[0]==204
                assert call("/rest/run","queued")[0]==204
                deadline=time.monotonic()+15
                while json.loads(call("/rest/status")[1])!="complete":
                    if time.monotonic()>deadline: raise TimeoutError("REST vertical did not complete")
                    time.sleep(.02)
                assert json.loads(call("/rest/architecture")[1])=="# Architecture\nEntry: app.py"
                # Submit every other workflow with distinct inputs before waiting.
                for name in SELECTIONS:
                    if name=="architecture": continue
                    assert call("/rest/"+name+"/task",name)[0]==204
                    assert call("/rest/"+name+"/evidence","Evidence for "+name)[0]==204
                    assert call("/rest/"+name+"/run","queued")[0]==204
                deadline=time.monotonic()+15
                for name in SELECTIONS:
                    if name=="architecture": continue
                    while json.loads(call("/rest/"+name+"/status")[1])!="complete":
                        if time.monotonic()>deadline: raise TimeoutError("Workflow did not complete: "+name)
                        time.sleep(.02)
                    assert json.loads(call("/rest/"+name+"/result")[1])=="Draft for "+name
                assert json.loads(call("/rest/architecture")[1])=="# Architecture\nEntry: app.py"
                assert b'id="editor" hidden' not in page
                assert len(json.loads(call("/rest/editor/system/architecture")[1]))==3
                assert json.loads(call("/rest/editor/draft")[1])==[]
                draft=['set #REST:run "not executed"', 'get #REST:run']
                def save_draft(value):
                    assert call("/rest/editor/draft",value)[0]==204
                    assert call("/rest/editor/save","queued")[0]==204
                    deadline=time.monotonic()+10
                    while True:
                        status=json.loads(call("/rest/editor/status")[1])
                        stored=json.loads(call("/rest/editor/draft")[1])
                        if status=="saved" and stored==value: break
                        if time.monotonic()>deadline: raise TimeoutError("Editor save did not complete")
                        time.sleep(.02)
                save_draft(["not.registered"])
                try: call("/rest/editor/validate")
                except urllib.error.HTTPError as error: assert error.code==500
                else: raise AssertionError("Invalid draft validated")
                save_draft(draft)
                assert json.loads(call("/rest/editor/validate")[1])==2
                assert json.loads(call("/rest/status")[1])=="complete"
                try: call("/rest/editor/system/architecture",[])
                except urllib.error.HTTPError as error: assert error.code==403
                else: raise AssertionError("System routine write route accepted")
                try: call("/rest/unknown/task","unselected")
                except urllib.error.HTTPError as error: assert error.code==403
                else: raise AssertionError("Unselected workflow write accepted")
            except BaseException as exc: failure.append(exc)
            finally: finished.set()
        try:
            boot.start()
            assert docs["coder"]["scope_version"]==4
            rows=boot.execute("expose.status",token).require_success().value
            assert len(rows)==1 and rows[0]["identity"]==">webengine" and rows[0]["status"]=="STOPPED"
            assert boot.execute("expose.start >webengine","wrong-token").is_failure()
            boot.execute("expose.start >webengine",token).require_success()
            for runner in runner_names("all"):
                boot.execute("run.start "+runner,token).require_success()
            # A plain STATE write is not an event in the direct composition.
            boot.execute('set #REST:run "queued"',token).require_success()
            for _ in range(12): boot.step()
            assert boot.execute("get #REST:run",token).require_success().value=="queued"
            boot.execute('set #REST:run "ready"',token).require_success()
            assert boot.execute("run.validate "+EDITOR_ROUTINE,token).require_success().value==3
            assert boot.execute("state.copy #REST:editor:draft &R:other.draft",token).is_failure()
            assert boot.execute("state.copy #REST:unknown &R:coder.draft",token).is_failure()
            assert boot.execute("state.copy #REST:editor:draft &R:coder.draft","wrong-token").is_failure()
            # Deliberately granted in the test installation: LIB R must still deny.
            assert boot.execute("set "+ROUTINE+" []",token).is_failure()
            for name in SELECTIONS:
                assert boot.execute("run.validate "+flow(name)["routine"],token).require_success().value==3
            draft=["get "+ROUTINE]
            boot.execute("set "+DRAFT+" "+json.dumps(draft),token).require_success()
            assert boot.execute("get "+DRAFT,token).require_success().value==draft
            assert boot.execute("run.validate "+DRAFT,"wrong-token").is_failure()
            assert boot.execute("run.validate &R:other.draft",token).is_failure()
            assert boot.execute("run.validate "+DRAFT,token).require_success().value==1
            boot.execute("set "+DRAFT+' ["missing.provider"]',token).require_success()
            assert boot.execute("run.validate "+DRAFT,token).is_failure()
            assert boot.execute("delete "+DRAFT,token).is_failure()
            boot.execute("set "+DRAFT+" []",token).require_success()
            assert boot.execute("get "+DRAFT,token).require_success().value==[]
            assert boot.execute("run.validate "+DRAFT,token).is_failure()
            worker=threading.Thread(target=client)
            worker.start()
            deadline=time.monotonic()+60
            while not finished.is_set():
                if time.monotonic()>deadline: raise TimeoutError("HTTP client timed out")
                result=boot.step()
                if isinstance(result,Error): raise result
                time.sleep(.002)
            worker.join()
            if failure: raise failure[0]
            assert boot.execute("get "+DRAFT,token).require_success().value==[
                'set #REST:run "not executed"', 'get #REST:run']
            boot.execute("expose.stop >webengine",token).require_success()
            assert boot.execute("expose.status",token).require_success().value[0]["status"]=="STOPPED"
            boot.execute('set #REST:review:run "running"',token).require_success()
        finally: boot.close()
        # The next BOOT must preserve results but not silently replay old work.
        boot=compose(root,PROFILE,Provider(),policy,token,endpoint,console_docs=docs)
        try:
            boot.start()
            assert boot.execute("get #REST:review:run",token).require_success().value=="interrupted"
            assert boot.execute("get #CODERUNNER:REVIEW",token).require_success().value=="Draft for review"
            assert boot.execute("run.validate "+DRAFT,token).require_success().value==2
        finally: boot.close()
        lib=LibraryAdapter(str(root/"library/routines"),"RW")
        try:
            lib.set("editors:tools.definition.create",["get $x"])
            assert lib.get_entry("editors:tools.definition.create")== (True,["get $x"])
            assert "tools.definition.create" in lib.list_entries("editors")
            lib.set("editors:tools.definition.update",["get $y"])
            assert lib.get_entry("editors:tools.definition.create")[1]==["get $x"]
            lib.delete("editors:tools.definition.create")
            assert lib.get_entry("editors:tools.definition.create")== (False,None)
        finally: lib.close()
    print("CODERUNNER EXPOSE | OK | HTTPS, AC, TER, QC, STATE, LIB R/RW")

if __name__=="__main__": main()
