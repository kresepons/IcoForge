<!-- markdownlint-disable MD033 MD041 -->
<p align="center">
  <img src="icon.png" width="160" height="160" alt="IcoForge" />
</p>

<div align="center">

# IcoForge

<!-- prettier-ignore-start -->
<!-- markdownlint-disable-next-line MD036 -->
_✨ 拖入 PNG → 小尺寸优先 → 自动补齐七个尺寸，打包成一个 .ico ✨_
<!-- prettier-ignore-end -->

</div>

<p align="center">
  <img alt="platform" src="https://img.shields.io/badge/platform-Windows%2010%20%7C%2011-0078D6?logo=windows&logoColor=white">
  <img alt=".NET" src="https://img.shields.io/badge/.NET-8.0%20%7C%20WinForms-512BD4?logo=dotnet&logoColor=white">
  <br>
  <img alt="release" src="https://img.shields.io/github/v/release/kresepons/IcoForge?label=release&color=2ea44f">
  <img alt="downloads" src="https://img.shields.io/github/downloads/kresepons/IcoForge/total?color=%23ff69b4">
  <img alt="license" src="https://img.shields.io/github/license/kresepons/IcoForge">
  <img alt="stars" src="https://img.shields.io/github/stars/kresepons/IcoForge?style=social">
</p>

<p align="center">
  <a href="https://github.com/kresepons/IcoForge/releases/latest">
    <img alt="下载最新版" src="https://img.shields.io/badge/%E2%AC%87%20%E4%B8%8B%E8%BD%BD%E6%9C%80%E6%96%B0%E7%89%88-2ea44f?style=for-the-badge">
  </a>
</p>

## 简介

**IcoForge** 是一个拿来就用的本地多尺寸 ICO 生成器。把 PNG 拖进来——一张大图也行，一套不同尺寸的小图更好——它按「尺寸越小优先级越高」的规则为 16、24、32、48、64、128、256 七个尺寸挑选来源：优先使用同尺寸原图，缺的从更大的图里挑最小的一张缩小补齐，小图绝不放大，最后打包成一个 Windows 可识别的 `.ico` 文件。

提供两种形态：**网页版**是一个零依赖的单 HTML 文件，双击用浏览器打开即用；**桌面版**是单文件 exe（.NET 8 WinForms + WebView2，内嵌同一页面），下载走原生「另存为」对话框。两个版本的图片都只在本机处理，不上传服务器。

> [!NOTE]
> 大图硬缩到 16×16、24×24 时细节会糊成色块。想要清晰的小尺寸图标，最好单独拖入专门绘制的 16×16、24×24 小图，IcoForge 会自动优先采用它们；不提供也能生成，只是效果打折。

<p align="center">
  <img src="demo/compare.gif" width="560" alt="16px 的两种来源对比：由 256 缩小 vs 独立绘制" />
</p>
<p align="center">
  <sub>为什么建议单独提供小图？—— 上图左列全部由更大一档直接缩小（与 IcoForge 的缩小算法一致），右列按该尺寸独立重绘。可交互版见 <a href="demo/demo.html">demo/demo.html</a>。</sub>
</p>

## 即刻开始

> [!TIP]
> 双击即用，不需要安装；网页版把 `ico-generator.html` 存下来随时能开，两者功能完全一致。

<p align="center">
  <img src="demo/usage.gif" width="760" alt="IcoForge 使用流程演示" />
</p>
<p align="center">
  <sub>完整流程实拍（网页版与桌面版界面一致）：拖入大图自动补齐 → 独立小图优先 → 尺寸校验警告 → 勾选与命名 → 生成下载。静态分步图见 <a href="demo/usage-steps.png">demo/usage-steps.png</a>。</sub>
</p>

1. 打开 [Releases](https://github.com/kresepons/IcoForge/releases/latest)，下载 `IcoGenerator.exe` 到任意目录；网页版可另存仓库里的 `ico-generator.html`。
2. 双击运行，把 PNG 拖进窗口顶部的拖放区：可以只拖一张 1024×1024 大图，也可以把成套小图（16 / 24 / 32 / 48 / 64 / 128 / 256）一起拖进来。
3. 右侧实时预览每个尺寸的缩略图与来源（`原图 N×N` / `由 N×N 缩小` / `缺少来源`），在卡片上还能看到每张图「用于 …」或「暂未用到」，按需取消勾选某些尺寸。
4. 填好文件名，点「生成并下载 .ico」；桌面版会弹出「另存为」对话框，确认后保存。

> [!IMPORTANT]
> 只接受**正方形 PNG**，边长白名单为 16 / 24 / 32 / 48 / 64 / 128 / 256 / 512 / 1024。非 PNG、非正方形、超过 1024 或不在列表内的尺寸会弹出琥珀色警告且不会入池。

## 功能

| 功能 | 说明 |
|---|---|
| **图片池与优先级** | 拖入多张图按实际边长入池，同尺寸新图自动替换旧图；每个目标尺寸优先用同尺寸原图，否则由更大的图中最小的一张逐级减半缩小而来 |
| **自动补齐全套尺寸** | 只拖一张大图也能生成完整 16~256 七尺寸 ico；32 及以上只能由大图提供，小图（16/24）在大图缺席时由更接近的尺寸回退生成 |
| **尺寸校验与警告** | PNG 文件头魔数 + 尺寸白名单双重校验；非 PNG、非正方形、超 1024、不在列表内逐条列出琥珀色警告，合规文件照常入池 |
| **实时预览与勾选** | 七个尺寸各占一行：缩略图、来源标签、勾选框；每张图卡片显示「用于 … / 暂未用到」，缺来源的尺寸标灰并提示「再拖入一张 N×N 或更大的图就能补齐」 |
| **标准 ICO 编码** | 256×256 用 PNG 压缩，其余用 32 位 BMP（DIB）+ AND 掩码，方向、alpha 与半透明均经 Pillow 解码校验；Windows 任务栏、桌面、资源管理器均可识别 |
| **双形态分发** | 网页版单 HTML 零依赖；桌面版单文件自包含 exe，无需安装 .NET，页面与图标内嵌，另存为走原生对话框 |
| **全程本地** | 无网络请求、无遥测，图片只在本机内存中处理；网页版把 HTML 发给同事也能直接用 |

## 常见问题

### 小尺寸图标发糊怎么办

16×16、24×24 只能容纳很少的像素，大图直接缩小细节必然丢失。分别为这两个尺寸绘制简化版小图并一起拖入，IcoForge 会自动优先采用；没有小图时由大图回退生成，仍可正常使用。

### 拖入的图片为什么被警告

支持列表是正方形 PNG 且边长限定为 16 / 24 / 32 / 48 / 64 / 128 / 256 / 512 / 1024。100×100 这类不在列表内的尺寸、64×32 这类非正方形、2048×2048 这类超限图，以及伪装成 PNG 的其他格式，都会被拒收并逐条说明原因；同一次拖入的合规文件不受影响。

### 双击 exe 没有反应或被系统拦截

桌面版依赖系统 **WebView2 Runtime**（Win11 自带，装了新版 Edge 的 Win10 一般也有），缺失时会弹提示而不是闪退。exe 未做数字签名，通过网络下载后首次运行可能被 SmartScreen 拦截，点「更多信息 → 仍要运行」即可。

### 网页版和桌面版有什么区别

页面与生成逻辑完全相同。桌面版把「生成并下载」换成 Windows 原生「另存为」对话框，页面内嵌在 exe 里不用单独带文件；网页版则哪里都能跑，发给同事、放 U 盘都行。

## 系统要求

| 项目 | 要求 |
|---|---|
| 系统 | **64 位 Windows 10 / Windows 11** |
| 架构 | x64（Intel / AMD） |
| 运行库 | 桌面版：WebView2 Runtime（Win11 自带）；网页版：现代浏览器（Chrome / Edge / Firefox） |
| 不支持 | Windows 7 / 8 / 8.1、32 位系统 |

从源码构建桌面版需要 .NET 8 SDK；重新生成应用图标需要 Python 3.10+ 与 Pillow（可选）。

## 从源码运行

网页版无需构建，直接双击打开 `ico-generator.html`。

桌面版（在仓库根目录）：

```bat
cd app
dotnet build -c Release
dotnet publish -c Release -r win-x64 --self-contained true -p:PublishSingleFile=true -p:IncludeNativeLibrariesForSelfExtract=true -p:EnableCompressionInSingleFile=true -p:DebugType=none -p:DebugSymbols=false -o publish
```

产物为 `app\publish\IcoGenerator.exe`（单文件自包含，约 66 MB），可直接分发或作为 Release 附件上传。

重新生成应用图标（可选，需 `pip install pillow`）：

```bat
py app\gen_app_icon.py <输出目录>
```

桌面版内置自检（无界面自动完成「加载页面 → 拖入测试图 → 打包 → 下载 → 校验 ico 文件头」）：

```bat
ICO生成器.exe --selftest <输出目录>
```

## 项目结构

```
ico-generator.html        网页版主程序：图片池、尺寸匹配、ICO 编码与界面（单文件）
app/
    IcoGen.csproj         .NET 8 WinForms + WebView2 工程文件
    Program.cs            桌面壳：窗口、下载另存为、--selftest 自检入口
    app.ico               应用图标（16~256 七个尺寸）
    gen_app_icon.py       图标生成脚本（Pillow，可复现 icon.png / app.ico）
icon.png / icon-16.png / icon-24.png   品牌图标（256 缩小版；16、24 为原生重绘，避免缩小发糊）
demo/
    gen_demo.py           演示素材与对比 GIF 生成脚本（Pillow）
    compare.gif           16px 来源对比动图（README 简介 所用）
    demo.html             可交互的尺寸对比页
    sun-256.png           演示主题原图（琥珀太阳）
    from-large/ native/   两套 16~256 演示 PNG（缩小版 / 独立重绘版）
    usage.gif             使用流程演示动图（README 即刻开始 所用）
    usage-steps.png       使用流程静态分步图（2×2）
    gen_usage_gif.py      使用演示生成脚本（Playwright 驱动真实页面截图）
LICENSE                   MIT 许可证
README.md                 本说明
```

## 声明与许可

### 开源许可

本项目采用 [`MIT`](./LICENSE) 许可证。

### 分发说明

本仓库分发的 exe 由 .NET 8 自包含发布打包，内嵌 WebView2 加载的页面与多尺寸应用图标。程序完全在本地运行，不联网、不收集任何信息，也不修改除用户指定输出路径之外的文件。

### 责任豁免

本项目按「原样」提供，作者不对使用本项目造成的任何直接、间接或衍生损失负责。

## 鸣谢

### 开源库

| 库 | 用途 |
|---|---|
| [.NET](https://dotnet.microsoft.com/) | 桌面版运行时与 WinForms |
| [WebView2](https://learn.microsoft.com/microsoft-edge/webview2/) | 桌面版内嵌浏览器内核 |
| [Pillow](https://github.com/python-pillow/Pillow) | 应用图标的生成与 ICO 校验 |

### 开发工具

本项目在 [腾讯 WorkBuddy](https://www.workbuddy.cn/) 中完成界面设计、代码迭代、打包验证与文档撰写。

## 反馈

- 遇到问题请到 [Issues](https://github.com/kresepons/IcoForge/issues) 反馈，附上系统版本、拖入的图片尺寸与复现步骤会快很多。
