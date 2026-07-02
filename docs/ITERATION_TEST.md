# 迭代修改功能测试指南

## 🎯 测试场景

### 场景 1：首次生成（新项目）

1. **输入需求**
   ```
   开发一个简单的计算器
   ```

2. **点击"生成项目"**

3. **预期结果**
   - ✅ 生成全新的计算器项目
   - ✅ 工作区创建 main.py（约 8,000+ 字符）
   - ✅ 系统消息显示 "✅ 项目生成完成！"

---

### 场景 2：迭代修改（基于现有项目）

1. **确认已有项目**
   - workspace 目录中存在 main.py

2. **输入修改意见**
   ```
   添加科学计算功能（sin、cos、tan）
   ```

3. **点击"生成项目"**

4. **预期结果**
   - ✅ 读取现有 main.py 代码
   - ✅ 在需求前添加代码上下文
   - ✅ 系统消息显示 "🚀 开始修改项目..."
   - ✅ 生成包含原功能 + 新功能的完整代码
   - ✅ 系统消息显示 "✅ 项目已更新！"

---

## 📊 日志对比

### 新项目生成
```
13:41:42 [INFO] Architect 开始生成完整代码: simple_text_editor
13:41:42 [INFO] Calling invoke_llm with prompt_id=architect_code, requirement=简单的文本编辑器
```

### 修改项目
```
13:50:00 [INFO] 检测到现有项目，添加到修改上下文 (16294 字符)
13:50:00 [INFO] Architect 开始生成完整代码: simple_text_editor
13:50:00 [INFO] Calling invoke_llm with prompt_id=architect_code, requirement=[现有代码修改请求]
```

---

## 🔍 如何验证修改生效

### 方法 1：查看日志
搜索 "检测到现有项目"

```bash
# Windows
findstr /C:"检测到现有项目" *.log

# 或查看时间戳
```

### 方法 2：对比代码
```bash
# 备份修改前
copy workspace\main.py workspace\main_backup.py

# 修改后再对比
fc workspace\main.py workspace\main_backup.py
```

### 方法 3：测试功能
运行生成的项目，验证修改的功能是否可用

---

## 💡 使用示例

### 示例 1：文本编辑器迭代

```python
# 第 1 轮：生成基础版本
你: 开发一个文本编辑器
IAS: ✅ 项目生成完成！

# 第 2 轮：添加功能
你: 添加查找替换功能（Ctrl+F）
IAS: ✅ 项目已更新！

# 第 3 轮：继续添加
你: 添加行号显示
IAS: ✅ 项目已更新！

# 第 4 轮：添加语法高亮
你: 为 Python 代码添加语法高亮
IAS: ✅ 项目已更新！
```

### 示例 2：计算器迭代

```python
# 第 1 轮
你: 开发一个计算器
IAS: ✅ 项目生成完成！

# 第 2 轮
你: 添加历史记录功能
IAS: ✅ 项目已更新！

# 第 3 轮
你: 添加键盘快捷键支持
IAS: ✅ 项目已更新！
```

---

## ⚙️ 技术实现

### 修改点 1：GUI 检测现有项目

**文件**: `src/ias/interface/gui.py`

```python
# 检测是否是迭代修改
existing_main_py = workspace / "main.py"
is_iteration = existing_main_py.exists()

# 如果是迭代修改，读取现有代码作为上下文
if is_iteration:
    existing_code = existing_main_py.read_text(encoding="utf-8")
    requirement = f"[现有代码修改请求]\n\n{existing_code}\n\n[修改要求]\n{requirement}"
```

### 修改点 2：Prompt 区分场景

**文件**: `src/ias/prompts/templates/architect_code.yaml`

```yaml
## 场景判断

**重要：请先判断当前是哪种场景：**

1. **全新开发**：如果需求描述中没有 "[现有代码修改请求]" 标记
   - 从零开始生成完整代码

2. **迭代修改**：如果需求描述中包含 "[现有代码修改请求]" 标记
   - 标记后的 "[现有代码]" 部分是当前代码
   - 标记后的 "[修改要求]" 部分是用户提出的修改意见
   - **保留现有代码的所有功能**，在此基础上添加/修改/删除
   - 生成完整的修改后代码
```

---

## ⚠️ 注意事项

### 1. 工作区目录
- 每次修改都使用**同一个工作区目录**
- 如果需要全新项目，切换到新的工作区目录或删除旧的 main.py

### 2. 上下文长度
- 现有代码会添加到需求中
- 如果代码太长（超过 30,000 字符），可能会影响 API 调用
- StepFun API 有上下文长度限制

### 3. 修改质量
- LLM 可能不完全保留所有细节
- 建议修改后仔细审查代码
- 复杂修改可能需要多次迭代

---

## 🚀 快速测试

1. **启动 GUI**
   ```bash
   python run_gui_stepfun.py
   ```

2. **首次生成**
   - 输入：`开发一个计算器`
   - 点击"生成项目"

3. **迭代修改**
   - 输入：`添加科学计算功能`
   - 点击"生成项目"

4. **验证修改**
   - 查看文件树中的 main.py
   - 确认新功能已添加
