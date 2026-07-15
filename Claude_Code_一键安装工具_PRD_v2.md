# Claude Code 一键安装配置工具 —— 产品需求文档（PRD）

版本：v2.0（精简修订版）
更新日期：2026-07-14
状态：待开发
目标平台：Windows 10 / Windows 11（仅限 64 位）
定位：闲鱼小额付费工具，非商业化长期产品，不追求护城河

---

## 1. 项目目标

开发一个 Windows 桌面小工具，让完全不懂命令行的用户，通过简单 GUI 一键完成：

- Node.js 环境安装（内置离线包，不依赖网络下载）
- Claude Code 命令行工具安装（走国内 npm 镜像）
- DeepSeek API Key 配置

**核心卖点：全程无需翻墙，傻瓜式操作，装完可以把本工具删除，不影响后续使用。**

**明确不做**：不提供"Claude 官方模型"选项。原因：Claude 官方服务对中国大陆的账号注册、实名核验（KYC）、支付均有严格限制，配代理也解决不了这些问题，容易导致用户装完发现"根本用不了官方模型"而产生退款/差评。本工具只聚焦 DeepSeek 一条路径。

---

## 2. 目标用户

- 不熟悉命令行操作的 Windows 用户，想用 Claude Code + DeepSeek
- 希望全程不翻墙就能跑起来的用户

---

## 3. 技术选型

| 项目 | 选型 | 说明 |
|---|---|---|
| GUI 框架 | tkinter（或 PySide6） | Python 自带，够用，不追求华丽界面 |
| 打包分发 | PyInstaller（`--onefile`） | 不用 Nuitka + Inno Setup，编译时间和维护成本对这个体量不划算 |
| Node.js | 内置离线安装包（.msi），随工具一起分发，不联网下载 | 稳定可靠，避免下载失败/镜像不通的风险；且长期保留、不卸载 |
| Claude Code 安装 | `npm install -g @anthropic-ai/claude-code`，registry 指向 `registry.npmmirror.com` | 该 npm 包通过 per-platform optional dependency 分发原生二进制，走国内镜像全程无需翻墙 |
| 代码签名 | 暂不做 | 一年几百到上千元成本，对闲鱼小工具不划算；如后续走量再考虑 |
| 授权验证机制 | 不做 | 增加成本，且"联网验证授权"这类行为本身容易被杀毒软件判定为可疑 |

---

## 4. 安装流程

### 4.1 Node.js 检测与安装

```
检测本机 Node.js（node --version）
├── 未安装
│     → 静默安装内置 Node.js 离线包（msiexec /qn，全静默无 UI）
│     → 继续下一步
├── 已安装且版本 ≥ 最低要求
│     → 跳过，不做任何改动
│     → 继续下一步
└── 已安装但版本过低
      → 弹窗提示："检测到已安装 Node.js vX.X，版本较低，是否升级到 vX.X？"
      ├── 用户点击"确认升级"
      │     → 直接运行内置的新版本 MSI 安装程序
      │       （Windows Installer 的 Major Upgrade 机制会自动处理旧版本移除，
      │       不需要手动先卸载再安装，减少一个可能出错的环节）
      │     → 继续下一步
      └── 用户点击"取消"
            → 弹窗/日志明确说明："未升级 Node.js，无法继续安装 Claude Code"
            → 提供"退出程序"选项，不允许卡在无响应状态
            → 终止安装流程
```

**必须遵守的实现细节（Windows 专属坑）**：

- 使用 `subprocess.run()` 直接等待本脚本启动的 msiexec 子进程结束，不要用 `tasklist` 轮询进程名判断是否完成（msiexec 进程可能残留但不代表未完成，会导致误判卡死）。
- 检查 `returncode`：`0` 成功；`1602` 用户取消；`3010` 成功但需重启；其他视为失败并给出错误码和建议。
- 设置 `timeout=600` 防止无限等待。
- 该调用放入单独线程执行，避免阻塞 GUI 主线程界面卡死。
- 安装完成后，需要从注册表重新读取 PATH 并合并进当前进程 `os.environ`（MSI 装完不会自动刷新 Python 进程已缓存的 PATH）。

### 4.2 安装 Claude Code

- 临时设置 npm registry 为国内镜像：
  ```
  npm config set registry https://registry.npmmirror.com
  ```
- 执行：
  ```
  npm install -g @anthropic-ai/claude-code
  ```
- 实时捕获 stdout/stderr，显示在 GUI 日志区（可滚动、可复制）。
- 安装完成后验证：新开一个子进程执行 `claude --version`，不要复用之前已经打开的旧进程/旧 PATH 缓存。

### 4.3 配置 DeepSeek API Key

- 弹窗要求输入 API Key。
- 格式校验：非空、长度 ≥ 20 字符、不含空格和控制字符。不强制校验前缀（不同厂商格式不同）。
- 直接写入 `~/.claude/settings.json`（这是 Claude Code 官方读取配置的标准位置，不管用户以后从哪个终端、哪个目录启动 `claude` 都能读到，不依赖本工具是否还留在用户电脑上）：

  ```json
  {
    "env": {
      "ANTHROPIC_BASE_URL": "https://api.deepseek.com/anthropic",
      "ANTHROPIC_AUTH_TOKEN": "<用户输入的 API Key>",
      "ANTHROPIC_MODEL": "deepseek-v4-pro",
      "ANTHROPIC_SMALL_FAST_MODEL": "deepseek-v4-flash"
    }
  }
  ```

- 配置完成后弹出提示："配置完成，现在可以在任意位置打开命令行输入 claude 使用，本工具可以直接删除。"

---

## 5. 权限与安全设计

- **本工具本身不要求管理员权限**：仅在安装 Node.js 官方 MSI 时会弹出一次标准的 Windows 用户账户控制（UAC）确认窗口。UAC 弹窗显示的是 Node.js 官方安装程序的信息（有数字签名），属于正常的软件安装行为，用户可以放心点击"是"。相比用免安装版 zip 解压到 AppData + 自改注册表，msiexec + 官方签名 MSI 的行为模式对杀毒软件更友好，反而不容易触发误报。
- **不引导用户关闭杀毒软件/添加白名单**：这个动作本身会让用户怀疑软件安全性。通过调用系统自带 msiexec + 官方签名 MSI 的路径，整个安装链路在杀软看来都是正常行为，不需要用户自己去操作安全软件。
- **API Key 只写本地文件，不经过任何服务器**，需要在产品说明里明确告知用户，增加信任感。

---

## 6. 错误处理与用户体验

| 要求 | 说明 |
|---|---|
| 状态反馈 | 每一步都要有明确的成功/失败/进行中状态 |
| 友好错误信息 | 给出具体错误码 + 解决建议，而不是抛出原始异常 |
| 进度指示 | 耗时操作放入子线程，避免界面假死 |
| 日志可复制 | 方便用户反馈问题时贴给你远程排查 |
| 中止时有明确提示 | 任何流程中止（如用户取消升级 Node.js）都要说明原因，不能静默退出 |

---

## 7. 已知风险与规避方案汇总

| 风险 | 规避方案 |
|---|---|
| msiexec 进程残留导致误判安装未完成 | 用 `subprocess.run()` 等待具体子进程，不用 `tasklist` 扫描进程名 |
| 用户已有 Node.js 版本过低，直接覆盖影响其他项目 | 弹窗让用户确认后再升级，不静默替用户做主 |
| 用户取消升级后程序无响应 | 明确提示原因 + 提供退出选项 |
| PATH 未刷新导致装完验证失败 | 从注册表重新读取 PATH 合并到当前进程，且验证步骤用全新子进程 |
| npm 安装网络失败 | registry 使用国内镜像 `registry.npmmirror.com`，全程不依赖 `claude.ai` / `registry.npmjs.org` |
| Windows Defender 误报 | 全程走系统组件（msiexec）+ 官方签名 MSI 的标准安装链路，不引导关闭杀毒软件；如预算允许后续可给本工具 exe 加代码签名 |
| Claude 官方模型选项造成用户误解 | 本版本不提供该选项，只支持 DeepSeek |
| DeepSeek 模型名称变更 | 使用 `deepseek-v4-pro` / `deepseek-v4-flash`（`deepseek-chat` 等旧别名 2026-07-24 起停用），Base URL 允许用户自行修改以应对未来变化 |

---

## 8. 测试用例

| 测试场景 | 预期结果 |
|---|---|
| 全新 Windows 10/11，无 Node.js | 静默装内置 Node.js → 装 Claude Code → 配置 Key → 验证成功 |
| 已装 Node.js 且版本达标 | 跳过 Node.js 安装步骤，直接进入 Claude Code 安装 |
| 已装旧版本 Node.js | 弹窗提示升级 → 确认后直接装新版 MSI（触发 Major Upgrade）→ 继续 |
| 用户取消 Node.js 升级 | 明确提示原因，安装流程终止，无卡死 |
| npm 安装网络异常 | 日志显示明确错误，提示检查网络 |
| 用户输入无效 API Key | 校验不通过，提示具体原因（长度/格式） |
| 装完后删除本工具 | 用户仍可在任意终端正常使用 `claude`（因为配置写在 `settings.json`，不依赖本工具） |

---

## 9. 交付物清单

- [ ] Windows 安装包（PyInstaller 打包的单文件 exe）
- [ ] 内置 Node.js 离线安装包（.msi）
- [ ] 简单图文使用说明（中文）

---

## 10. 明确不做的功能（相对上一版 PRD 的删减）

- Claude 官方模型接入选项及代理配置
- 联网授权验证机制
- Nuitka 编译 + 代码签名证书
- 完整卸载功能（Node.js 卸载涉及误删用户已有环境的风险，暂不提供自动卸载，仅提供"打开控制面板卸载程序"的引导链接）
- 多 Node.js 版本共存管理（不支持，也不需要，因为 Node.js 长期保留不冲突处理）
