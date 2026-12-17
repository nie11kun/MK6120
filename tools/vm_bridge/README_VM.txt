MK6120 SinuTrain 4.93 HF5 虚拟机实时截图与部署桥接说明
==========================================================

1. 确保 VMware 虚拟机中已开启共享文件夹，宿主机路径：
   c:\Users\Marco Nie\Development\WorkProgram\MachineProgramBackups\MK6120(#2-沈阳黎明)
   对应虚拟机内的共享目录（通常为）：
   \\vmware-host\Shared Folders\Development\WorkProgram\MachineProgramBackups\MK6120(#2-沈阳黎明)

2. 在虚拟机资源管理器打开上述目录下的 tools\vm_bridge，双击运行：
   vm_agent.bat
   （保持弹出的命令行窗口处于打开状态，请勿关闭。）

3. 代理启动后，宿主机可通过 tools/vm_bridge/host_sinutrain_shot.py 自动：
   - 备份虚拟机当前 C:\Siemens\SinuTrain\SINUMERIK CNC-SW 840D sl 4.93 HF5\hmi；
   - 将本仓库 HMI/{cfg,hlp,ico,lng,proj} 同步到 oem\sinumerik\hmi\，user 配置同步到 user\sinumerik\，并清理 hlp 缓存；
   - 自动切换语言刷新界面并采集 800x600 HMI 截图；
   - 完成后还原 SinuTrain 原始 hmi 目录。
