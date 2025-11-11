# 大语言模型应用弹幕分析挖掘

 学号：102301518  
 课程：2025软工K班个人编程任务  


本项目通过爬取 Bilibili 平台中与“大语言模型”“LLM”相关的视频弹幕，分析用户对大模型应用场景的真实反馈，并进行词云可视化与结论归纳。

 功能亮点

  真实爬取 B站综合排序前300视频的弹幕
  自动过滤“666”“哈哈哈”等噪声弹幕
  统计 LLM 应用场景 Top 8 并导出 Excel
  生成高分辨率中文词云图（1600×900）
  输出用户对 LLM 的主流看法与趋势判断

技术栈

语言：Python 3.10+
爬虫：`requests` + B站公开 API
数据处理：`pandas`, `collections.Counter`
文本分析：`jieba` 中文分词
可视化：`wordcloud`, `matplotlib`
依赖管理：`requirements.txt`



1. 克隆仓库
   ```bash
   git clone https://github.com/nmsl450/102301518
   cd 102301518