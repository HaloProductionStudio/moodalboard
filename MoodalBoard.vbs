' MoodalBoard launcher: starts the local address if it is not running, then opens the app in the browser.
' Opened this way (http://localhost:8377) the browser asks for the microphone once and remembers the answer.
Option Explicit
Dim sh, url, up, i
Set sh = CreateObject("WScript.Shell")
url = "http://localhost:8377/"

Function IsUp()
  Dim rq
  IsUp = False
  On Error Resume Next
  Set rq = CreateObject("MSXML2.ServerXMLHTTP.6.0")
  rq.setTimeouts 400, 400, 400, 400
  rq.Open "GET", "http://127.0.0.1:8377/ping", False
  rq.Send
  If Err.Number = 0 Then
    If rq.Status = 200 And rq.responseText = "moodalboard" Then IsUp = True
  End If
  On Error GoTo 0
End Function

up = IsUp()
If Not up Then
  sh.CurrentDirectory = "C:\Halo\products\moodalboard"
  sh.Run "cmd /c node serve.js", 0, False
  For i = 1 To 40
    WScript.Sleep 150
    If IsUp() Then
      up = True
      Exit For
    End If
  Next
End If

If up Then
  sh.Run url
Else
  MsgBox "MoodalBoard could not start its local address (port 8377)." & vbCrLf & "Tell Claude; the app still opens from index.html in the meantime.", 48, "MoodalBoard"
End If
