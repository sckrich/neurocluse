import html
import re
from bs4 import BeautifulSoup

def convert_to_html(text: str) -> str:
    import markdown
    
    """
    Конвертация текста в форматированный HTML
    с сохранением исходного форматирования
    """
    html_content = markdown.markdown(text)
    
    soup = BeautifulSoup(html_content, 'html.parser')
    
    styled_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Response</title>
        <style>
            body {{ font-family: Arial, sans-serif; line-height: 1.6; }}
            h1, h2, h3 {{ color: #2c3e50; }}
            ul, ol {{ padding-left: 20px; }}
            li {{ margin-bottom: 5px; }}
            pre {{ background: #f4f4f4; padding: 10px; border-radius: 5px; }}
            code {{ background: #f4f4f4; padding: 2px 5px; border-radius: 3px; }}
            blockquote {{ 
                border-left: 3px solid #3498db;
                padding-left: 10px;
                margin-left: 0;
                color: #555;
            }}
        </style>
    </head>
    <body>
        {str(soup)}
    </body>
    </html>
    """
    return styled_html

def convert_to_markdown(text: str) -> str:
    import markdown
    """
    Конвертация текста в чистый Markdown
    с улучшенным форматированием
    """
    text = re.sub(r'\*\*(.*?)\*\*', r'**\1**', text)
    text = re.sub(r'\*(.*?)\*', r'*\1*', text)
    text = re.sub(r'`{3}(.*?)`{3}', r'```\n\1\n```', text, flags=re.DOTALL)
    text = re.sub(r'(\d+)\.\s+', r'\1. ', text)
    text = re.sub(r'-\s+', r'- ', text)
    text = re.sub(r'^(#{1,6})\s+(.*)$', r'\1 \2', text, flags=re.MULTILINE)
    
    return markdown.markdown(text)

def convert_to_markdown(text: str) -> str:
    """Конвертация текста в Markdown (простая реализация)"""
    return text