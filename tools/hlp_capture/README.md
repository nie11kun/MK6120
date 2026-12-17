# MK6120 HMI 在线帮助（hlp）制作与采图工具

用于生成和维护 `HMI/hlp/{chs,eng,rus}/` 下的 SINUMERIK HMI 在线帮助：YAML 单一源编写、`.com` 帮助链接维护、SinuTrain 4.93 HF5 实机截图与自动化审计。

所有命令均在 **MK6120 仓库根目录** 下执行：`python tools/hlp_capture/<脚本>`。

## 1. 内容与审计规范

- **面向终端操作人员**：只写操作流程、参数含义、取值原则与调整效果；**严禁出现变量名/数组下标、NC/HMI 下标换算、`.SPF` 文件名或口令解锁公式**。
- **格式保持西门子原生**：UTF-8 BOM + CRLF 换行、`main.css` 既有 class，`user_guide.xml` 使用 Tab 缩进。
- **三语同步**：`hlp_src/chs|eng|rus/` 的文件结构、锚点编号（`S1D1`..`S29D...`）与截图文件名保持完全一致；界面参数名、下拉项、软键与程序提示必须 100% 照抄对应语言的 `HMI/lng/almc_<lng>.txt` 与 `CMA/*.SPF` 原文。

## 2. 常用命令

1. 生成参数清单与 NC 交叉调研卷宗：
   ```powershell
   python tools/hlp_capture/inventory.py
   python tools/hlp_capture/xref.py
   ```
2. 构建三语 HTML 与目录（支持 `--lng chs|eng|rus`）：
   ```powershell
   python tools/hlp_capture/build_hlp.py --lng chs
   python tools/hlp_capture/build_hlp.py --lng eng
   python tools/hlp_capture/build_hlp.py --lng rus
   ```
3. 重挂 `.com` 帮助链接：
   ```powershell
   python tools/hlp_capture/link_help.py --relink-all
   python tools/hlp_capture/link_help.py --relink-all --write
   ```
4. 自动化审计（`--skip-imgs` 仅用于采图前）：
   ```powershell
   python tools/hlp_capture/audit_hlp.py --lng chs
   python tools/hlp_capture/check_mapping.py --lng chs
   ```
5. 图片压缩：使用 `tinifier.bat HMI/hlp/<lng>/UserGuide/resources/img` 压缩新增或更新的截图。
