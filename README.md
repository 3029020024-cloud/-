# 东方女性数字人 - Blender 自动构建起步项目

本仓库通过 GitHub Actions 在云端运行 Blender，无需在手机安装 Blender。

## 手机上怎么运行

1. 打开仓库的 **Actions** 页面。
2. 选择左侧 **Build Blender Character**。
3. 点击 **Run workflow**，再点绿色的 **Run workflow** 确认。
4. 等待任务完成（绿色勾号）。
5. 打开本次运行记录，滚动到页面底部 **Artifacts**。
6. 下载 `east-asian-character-blockout`，解压后得到 `.blend` 和 `.fbx`。

## 文件说明

- `scripts/create_character.py`：程序化生成基础人物比例白模、简单五官/头发占位、材质、相机和灯光，并导出 Blender 与 FBX 文件。
- `.github/workflows/build-model.yml`：云端自动构建流程。

## 重要说明

当前输出是**基础比例白模/造型占位模型**，不是电影级精细数字人。它没有专业的面部拓扑、毛发系统、完整骨骼绑定、表情 Blendshapes 或高质量皮肤贴图。后续需要继续制作精细头部、真实头发、服装、拓扑、骨骼和表情系统。
