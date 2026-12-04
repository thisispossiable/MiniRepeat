# 提交前和答辩准备

## 重要日期

作业 PDF 写的是 **2026 年 12 月 4 日中午提交**；viva 另行安排，PDF 说最迟 12 月 11 日。
请以 Canvas 的实际截止时间、时区及你的个人展示通知为准。三天准备展示不等于提交截止也有三天。

## 必须自己完成的事

1. **Extended 要求**：你已确认自己属于 Extended，必须读一篇学术论文，并写 2–3 段综述。
2. 打开工作区上一级的 `MiniRepeat-report-draft.md` 和生成的 Word 草稿，逐句核对，
   改成你自己的表述。不能把未阅读的内容写成自己读过，也不能虚构合作情况。AI 已参与
   选题、生成代码、示例、测试、报告草稿和解释，请按实际情况如实披露。
3. 学校报告第一页要求姓名、学号、**仓库 URL 和将被评分的 commit hash**。补齐四项。
   将 PDF 正文限制在 4 页以内；完整语义可放附录。检查转换后的页数、
   表格和规则是否清楚。
4. 自己创建仓库，并确认老师有权访问；学校 GitLab 或课程允许的平台均可。不要把密码、
   token、学号或其他私密信息写进代码仓库。按课程要求分享权限。
5. 把最终版本推送到仓库，取得实际 commit hash，填进报告；**报告指定的 hash 必须已经
   推送，而且要包含你希望评分的代码**。如果之后改了代码，要重新提交、推送并更新报告中的 hash。
6. 将报告导出为 PDF，在 Canvas 上传并确认提交成功，保留提交确认。不要把本地草稿当成
   已提交的作业。报告草稿在仓库目录外，避免把报告写入 Git 导致 hash 循环变化。
7. 亲自运行项目、阅读关键代码，准备演示和口头解释。不要声称已经理解或测试了你没有做过的事情。

## Git 操作示例

以下只会初始化本项目子文件夹，不会把上一级文件夹里的课程文件一起提交。先在学校 GitLab
创建一个空项目，复制它显示的克隆地址；若学校要求使用特定 URL 或认证方式，以学校指引为准。
第一次使用 Git 如提示身份未设置，请按 Git 提示配置你自己的提交身份。

```powershell
cd "C:\Users\76560\Desktop\plpd\minirepeat"
git init
git status
git add .gitignore README.md SUBMISSION_GUIDE.md minirepeat.py test_minirepeat.py examples
git commit -m "Implement MiniRepeat language"
git branch -M main
git remote add origin <粘贴你创建的仓库地址>
git push -u origin main
git rev-parse HEAD
```

以上 `<...>` 是占位说明，不要连尖括号一起输入。如果仓库不是空的、认证失败或 Git 显示
其他错误，不要强制推送；先看错误并求助。若你后续更改了代码，检查 `git status`，再提交
和推送更新。复制最后一次成功推送的 `git rev-parse HEAD` 到报告中。

## 论文：只需理解一个点

建议读 Midtgaard 等人的 [论文 PDF](https://www.cs.tufts.edu/~nr/pubs/interps.pdf)：
先读摘要和第 1–2 页，重点看第 2 页的自然语义说明。作者研究如何把不同语义形式对应到
解释器实现，并分析性能选择。你可以联系本项目：规则说先求值循环次数，代码中的 `Repeat`
分支也先调用 `evaluate`，然后用固定次数执行循环体。不要声称论文证明了本项目正确或高效。

## 五分钟口头演示（可按自己习惯调整）

```powershell
cd "C:\Users\76560\Desktop\plpd\minirepeat"
python .\minirepeat.py .\examples\addition.mr 2 3
python .\minirepeat.py .\examples\factorial.mr 5
python .\minirepeat.py .\examples\repeat_snapshot.mr 3
python .\minirepeat.py .\examples\while_recheck.mr 3
python -m unittest -v
```

可以用英语这样解释，但不要死记；先确认自己懂意思：

- “The parser turns the program text into an abstract syntax tree.”
- “The interpreter executes the tree using a dictionary as the variable state.”
- “Repeat evaluates its count once before the loop. Changing the variable inside the body does not change the number of iterations.”
- “A while loop checks its condition again before each iteration.”
- “The tests provide evidence, but they are not a formal proof.”

例子 `repeat_snapshot.mr` 输入 3：开始 `count = 3, result = 0`；每一轮 result 加 1、
count 设为 0；三轮后 `count = 0, result = 3`。哪怕第一轮后 count 已经变为 0，
最初确定的次数仍是 3。`while_recheck.mr` 使用相同循环体，但每轮重新检查
`count > 0`，所以输入 3 时只执行一次并输出 1。查看 `minirepeat.py` 的 `execute`
函数，先计算 `count` 再进入 `for`。

## 展示前自测

- 不看稿能解释 `state`、AST、解析器和解释器分别是什么。
- 不看稿能解释 `repeat 0 times`、负次数、未定义变量和 `while` 不终止会怎样。
- 能指出 `repeat` 与课程 IMP 的差异，并说明普通 IMP 加新鲜计数变量也能模拟它。
- 能从两个数字手算两轮 Fibonacci，解释 `current` 和 `next` 的变化。
- 能说明论文的一个观点，以及其与项目的关系和不适用之处。
- 能诚实说明 AI 和其他人的参与，并解释你自己实际做了什么。
