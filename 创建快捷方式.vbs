' 创建桌面和开始菜单快捷方式
' 编码: GBK — 中文 Windows 标准编码，如在编辑器中乱码请用 GBK 重新打开
' 路径自动从脚本所在目录派生，无需修改
Set shell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")

' 自动获取脚本所在目录
scriptDir = fso.GetParentFolderName(WScript.ScriptFullName)
exe = scriptDir & "\ClearView.exe"
ico = scriptDir & "\icons\ClearView.ico,0"
wd  = scriptDir
desktop = shell.SpecialFolders("Desktop")

' Desktop shortcut
Set sc = shell.CreateShortcut(desktop & "\ClearView.lnk")
sc.TargetPath = exe
sc.IconLocation = ico
sc.WorkingDirectory = wd
sc.Description = "ClearView - JSON Viewer"
sc.Save

' Start Menu
startMenu = shell.SpecialFolders("Programs")
Set sc2 = shell.CreateShortcut(startMenu & "\ClearView.lnk")
sc2.TargetPath = exe
sc2.IconLocation = ico
sc2.WorkingDirectory = wd
sc2.Description = "ClearView"
sc2.Save

MsgBox "快捷方式已创建！" & vbCrLf & vbCrLf & _
       "桌面：ClearView.lnk" & vbCrLf & _
       "右键桌面的 ClearView -> 固定到任务栏", 64, "ClearView"
