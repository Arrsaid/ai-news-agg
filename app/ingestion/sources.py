from app.ingestion.blog import AnthropicBlog, RSSBlog

YOUTUBE_CHANNELS = [
    "@matthew_berman",
    "@MindMathMoney",
]

BLOGS = [
    RSSBlog("OpenAI", "https://openai.com/news/rss.xml"),
    AnthropicBlog(),
]
