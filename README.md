# MK6120 数控拉刀磨床系统程序

适用于 **SINUMERIK 840D sl** 系统的 **MK6120 数控拉刀磨床** 完整 NC 加工程序、EasyScreen 人机界面与在线帮助库（支持**中文 / 英文 / 俄文**三语切换）。

## 功能特性

* **工件类型**：支持 **平面拉刀** 与 **圆拉刀**（含分度、多槽/多头及自动分度模式）
* **磨削工序（9 大工序）**：前角、通磨（通磨槽 / 通磨外圆 / 圆弧轮廓）、平刃后角、铲背、齿背、齿端平面、吸铁台面、内圆加工、螺旋槽（含螺旋铲磨）
* **砂轮修整（3 种方式）**：单滚轮插补修整（含通用齿形、外部 CNC 齿形及双砂轮选择）、滚压轮成型修整、金刚笔修整；支持直径方向与厚度方向双模式，以及 50 条修整历史记录与工件数据关联恢复
* **自动对刀与基准校准**：支持测头校准、砂轮与测头相对基准校准、自动对刀（全测 / 前角 / 前角+底面 / 前角+后角 / 前+底+后）、齿轮/花键精度检测、螺旋槽导程测量
* **多语言支持**：HMI 文本（`almc_chs/eng/rus.txt`、`slam_chs/eng/rus.ts`、`oem_partprogram_messages_chs/eng/rus.ts`）、表格背景图（`ico800` / `ico1024`）、NC 运行状态/报警信息（`$AN_LANGUAGE_ON_HMI` 运行时分支）与联机在线帮助（`HMI/hlp/chs|eng|rus`）全面支持中 / 英 / 俄三语

## 仓库目录结构

| 目录 / 文件 | 说明 |
|---|---|
| `CMA/` | NC 循环子程序（`.SPF`），包含调度、修整、自动对刀、基准校准、磨削工序及多语言提示 |
| `DEF/MGUD.DEF` | 全局用户变量（GUD）定义文件；变量名超过 60 个时须将机床数据 `MD18120` 设为 `>= 70` |
| `MPF/MK6120.MPF` | 加工主程序入口，包含系统初始化速度/延时赋值与功能分发 |
| `SPF/` | 外部齿形子程序（`SHAPE/`、`CNCXY/`、`CNCZY/`、`LUOBU/`）及参数备份目录 |
| `HMI/cfg/` | HMI 界面配置文件（`custom.ini`、`easyscreen.ini`、`slamconfig.ini`、`slhlp.xml`、侧边导航栏配置） |
| `HMI/proj/` | EasyScreen 界面脚本（13 个 `.com` 文件） |
| `HMI/lng/` | 多语言文本（`almc_chs/eng/rus.txt`、区域菜单 `slam_chs/eng/rus.ts`、零件程序消息 `oem_partprogram_messages_chs/eng/rus.ts`） |
| `HMI/ico/` | HMI 图标及 `ico800` / `ico1024` 多语言表格底图；`Z_MK6120_1024picture/` 与 `Z_MK6120_1500_1024picture/` 为对应规格机型的 1024 分辨率背景替换包 |
| `HMI/hlp/` | SINUMERIK 在线帮助文档（`chs` / `eng` / `rus`），由 `tools/hlp_capture/` 工具链从 YAML 源构建 |
| `sinumerik/nck/extdev.ini` | 外置存储设备（前置 USB / 逻辑驱动器）配置文件 |
| `NC_PLC-variates.xml` / `NC_PLC-variates_ONE.xml` | 诊断界面 NC/PLC 变量监控表 |
| `tools/` | `gen_panel_tables.py`（多语言表格底图生成）、`vm_bridge/`（SinuTrain 4.93 HF5 桥接代理）、`hlp_capture/`（在线帮助 YAML 源与采图/审计工具链） |
| `Documents/` | 技术协议、试磨图纸、CAXA 齿形及数学推导参考资料 |

## 机床导入与部署指南

1. **导入 NC-Data**：
   * 将 `CMA/`、`DEF/MGUD.DEF`、`MPF/MK6120.MPF` 与 `SPF/` 分别拷入系统 **NC-Data** 对应目录（`CMA`、`DEF`、`MPF`、`SPF`）。
   * 确认机床通用数据 **`MD18120 >= 70`**，在系统界面**激活 `MGUD.DEF`**，随后**重启 NC**。
2. **导入 System-CF-Card（HMI 与系统配置）**：
   * 将 `HMI/` 下的 `cfg`、`hlp`、`ico`、`lng`、`proj` 五个目录拷入系统 CF 卡 **`oem/sinumerik/hmi/`** 对应目录。
   * 将 `sinumerik/nck/extdev.ini` 拷入 **`user/sinumerik/nck/extdev.ini`**；将 `NC_PLC-variates.xml` 拷入 **`user/sinumerik/hmi/template/variables/`**（如需在诊断界面查看，可在 `诊断 → NC/PLC变量` 中载入变量表）。
   * 若机床使用 `1024×768` 或 `1500` 规格面板背景，可从 `HMI/Z_MK6120_1024picture/` 或 `HMI/Z_MK6120_1500_1024picture/` 取出 `panel_0_0_chs.png`、`panel_0_1_chs.png`、`splash.png` 替换对应分辨率图片。
   * 导入或更新 `HMI` 文件后，**重启 HMI** 使其生效；若仅修改了在线帮助 `hlp/`，须删除 **`siemens/sinumerik/sys_cache/hmi/hlp/`** 缓存目录后重启 HMI。
3. **SinuTrain 4.93 HF5 验证与语言热刷新**：
   * 将本仓库的 `HMI/{cfg,hlp,ico,lng,proj}` 拷入 `SINUMERIK CNC-SW 840D sl 4.93 HF5\hmi\oem\sinumerik\hmi\` 并删除 `siemens\sinumerik\sys_cache\hmi\hlp`。
   * 进入 **调试（Setup）** 主画面，点击右侧 **`VS3 Change language`** 切换任意语言确认，再切回目标语言确认，即可触发界面与文本重载。
4. **首次配置初始化**：
   * 进入 **用户界面 → 扩展菜单 → 机床配置**（需输入解锁口令，请联系制造商），首次安装或重建 `MGUD.DEF` 后可先执行 **重置配置**，再按机床实际硬件配置调整开关项。

## 机床可选配置参数

> **下标说明**：NC 程序（`.SPF` / `MGUD.DEF` / `Parameter_Index.md`）采用 **`0-based`** 下标；EasyScreen 界面（`.com` 中 `/NC/_N_NC_GD2_ACX/...`）固定采用 **`1-based`** 下标（`HMI = NC + 1`）。

### 1. 机床配置界面开放参数（`a_setting.com` Mask1）

| 功能说明 | NC 下标 (`0-based`) | HMI 下标 (`1-based`) | 取值与说明 |
|---|---|---|---|
| 几何轴排列选择 | `TECHNOLOGY[309]` | `TECHNOLOGY[310]` | `0` = `XYZ` / `1` = `YZX` |
| 是否有圆拉刀 | `LADAO[256]` | `LADAO[257]` | `0` = 无 / `1` = 有（控制圆拉刀选项与相关界面显示） |
| 输入输出信号检测模式 | `LADAO[334]` | `LADAO[335]` | `0` = `$A_DBB` / `1` = `$A_IN` |
| 自动对刀-是否有第二基准测头 | `LADAO[498]` | `LADAO[499]` | `0` = 无 / `1` = 有（仅切换动态测头校准 X/Y 向第二测头通道，不改变界面显隐） |
| 是否有 左-后 修整器 | `LADAO[500]` | `LADAO[501]` | `0` = 无 / `1` = 有（控制滚轮选择中的左-后选项） |
| 平拉刀铲背进刀方向设置显示 | `LADAO[501]` | `LADAO[502]` | `0` = 无 / `1` = 有（控制铲背界面进刀方向选项显隐） |

### 2. 后台硬件与运行策略参数（`B_MACHINE_INI.SPF` / `MPF/MK6120.MPF` / `.com`）

| 功能说明 | NC 下标 (`0-based`) | HMI 下标 (`1-based`) | 取值与说明 |
|---|---|---|---|
| 是否有自动对刀 | `INI[69]` | `INI[70]` | `0` = 无 / `1` = 有（`B_MACHINE_INI.SPF` 固定置 `1`） |
| 砂轮驱动类型 | `INI[36]` | `INI[37]` | `0` = 模拟量 / `1` = 伺服 / `2` = 异步电机 |
| 修整轮驱动类型 | `INI[37]` | `INI[38]` | `0` = 模拟量 / `1` = 伺服 / `2` = 异步电机 |
| 磨削结束是否打开自动门/开关检查 | `INI[70]` | `INI[71]` | `0` = 否 / `1` = 是 |
| 程序结束砂轮是否停止 | `INI[79]` | `INI[80]` | `0` = 停 / `1` = 不停 |
| 砂轮是否恒转速模式 | `INI[144]` | `INI[145]` | `0` = 线速度换算转速 / `1` = 恒转速 (RPM) |
| 砂轮最高转速限制 | `INI[150]` | `INI[151]` | `MPF/MK6120.MPF` 预设 `12000` rpm |
| 滚轮最高转速限制 | `INI[151]` | `INI[152]` | `MPF/MK6120.MPF` 预设 `3000` rpm |
| 精简 / 扩展工艺显示 | `PROCESS[15]` | `PROCESS[16]` | `0` = 精简工艺 / `1` = 扩展工艺 |
| 测头测量机构配置（接近开关 / 测头 / 测头控制口） | `TOOL_SET[31]` / `[49]` / `[51]` | `TOOL_SET[32]` / `[50]` / `[52]` | 分别控制接近开关、测头使能与当前选用测量机构编号 |

## Quick Links

* [参数含义索引表](Parameter_Index.md)
* [M 代码标准索引](M-sympol_Index.md)
* [配置参数速查](配置参数.md)
* [HMI 在线帮助构建与采图工具链说明](tools/hlp_capture/README.md)
* [VM SinuTrain 4.93 HF5 桥接说明](tools/vm_bridge/README_VM.txt)
