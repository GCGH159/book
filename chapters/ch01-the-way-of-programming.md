# 第一章：编程之道

## 1.1 代码是写给人看的

> "Programs must be written for people to read, and only incidentally for machines to execute."
> — Harold Abelson

编程不仅仅是让计算机执行指令，更是一种与人沟通的方式。好的代码就像好的文章，读起来自然流畅。

## 1.2 简单胜于复杂

在软件开发中，**简单**是最难达到的境界。每多一层抽象、多一个条件分支，复杂度都在呈指数增长。

### 保持简单的几个原则

1. **单一职责** — 每个函数只做一件事
2. **最小惊讶** — 代码的行为应符合预期
3. **尽早返回** — 减少嵌套，提高可读性

```python
# ❌ 复杂的写法
def process(data):
    if data is not None:
        if len(data) > 0:
            result = []
            for item in data:
                if item.is_valid():
                    result.append(item.transform())
            return result
    return []

# ✅ 简单的写法
def process(data):
    if not data:
        return []
    return [item.transform() for item in data if item.is_valid()]
```

## 1.3 持续学习

技术在不断演进，作为开发者，保持好奇心和学习热情是最重要的品质。

---

*下一章：待更新*
