Set sh = CreateObject("WScript.Shell")
ps = Replace(WScript.ScriptFullName, "run-hidden.vbs", "render-queue.ps1")
sh.Run "powershell.exe -NoProfile -ExecutionPolicy Bypass -File """ & ps & """", 0, False
