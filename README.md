# DeskCat 桌面小猫

<p align="center">
  <img src="assets/startup/loading_cat.png" alt="DeskCat logo" width="220">
</p>

DeskCat 是一个 Windows 桌面小猫程序。它会待在你的桌面上，自己睡觉、吃猫粮、喝水、舔毛、伸懒腰、跑来跑去，也可以追着鼠标玩。

它不需要管理员权限，不监听键盘，不录屏，也不会读取你的桌面文件内容。

## 下载和运行

如果你只是想直接使用，不需要安装 Python，也不需要看源码。

1. 下载这个文件：

   [dist/DeskCat-windows.zip](dist/DeskCat-windows.zip)

2. 解压压缩包。
3. 双击 `DeskCat.exe`。
4. 启动时会看到黑猫加载图，等几秒后小猫会出现在桌面上。

如果 Windows 提示“未知发布者”或 SmartScreen 拦截，这是因为当前版本没有购买代码签名证书。点击“更多信息”，再点击“仍要运行”即可。

## 怎么操作

- 左键点击小猫：小猫会看你一眼、喵一下，然后走开。
- 右键点击小猫：打开控制面板。
- 在控制面板里可以选择小猫动作、切换候选猫、调整大小、暂停/恢复、启动番茄钟或退出程序。
- 关闭面板不会退出小猫；要退出请点面板里的“退出程序”。

## 主要功能

- 9 只内置候选猫，默认是小黑。
- 支持中英日三种语言。
- 支持用户上传猫咪照片，生成自己的像素猫。
- 支持 AI 精修，让猫咪像素图更细致。
- 支持躲猫猫，小猫会藏到桌面图标附近。
- 支持番茄钟，定时提醒休息。
- 小猫会偶尔送出小礼物：羽毛、鱼、树枝、叶子、铃铛、贝壳。
- 使用轻柔猫叫声，不使用 Windows 默认提示音。

## 隐私说明

DeskCat 默认在本地运行。

- 不需要管理员权限。
- 不监听键盘。
- 不录屏、不截图。
- 不读取桌面文件内容。
- 只读取你主动选择的猫咪图片。
- AI 精修只有在你确认后才会上传所选图片。
- API Key 不会保存到本地配置中。

## AI 精修说明

AI 精修是可选功能。普通使用不需要 API Key。

如果你要使用 AI 精修，可以在右键面板里选择 `AI 精修`，然后输入兼容 OpenAI 格式的中转平台 API Key。

当前默认接口：

```text
https://api.ofox.ai/v1
```

当前默认模型：

```text
volcengine/doubao-seedream-5.0-lite
```

## 从源码运行

开发者可以用下面的方式本地运行：

```powershell
python -m pip install -r requirements.txt
python src/desk_cat.py
```

## 重新打包

```powershell
powershell -ExecutionPolicy Bypass -File scripts/build_exe.ps1
```

打包结果在：

```text
dist\DeskCat.exe
```

## 适用系统

Windows 10 / Windows 11。
