import re
import pdfplumber
import docx
import openpyxl
from io import BytesIO
import logging

# Настройка логирования
logger = logging.getLogger('neuroshlyuz')

def extract_text_from_file(file_bytes: bytes, file_name: str) -> str:
    """Извлекает текст из файла в зависимости от его типа"""
    try:
        file_extension = file_name.lower().split('.')[-1] if '.' in file_name else ''
        logger.info(f"Обработка файла: {file_name}, расширение: {file_extension}")
        
        if file_extension == 'pdf':
            return extract_text_from_pdf(file_bytes)
        elif file_extension in ['docx', 'doc']:
            return extract_text_from_docx(file_bytes)
        elif file_extension in ['xlsx', 'xls']:
            return extract_text_from_xlsx(file_bytes)
        elif file_extension in ['txt', 'ts', 'js', 'py', 'java', 'cpp', 'c', 'html', 'css', 'xml', 'json', 'csv', 'md']:
            return extract_text_from_text(file_bytes)
        else:
            # Пробуем обработать как текстовый файл для неизвестных расширений
            logger.warning(f"Неизвестное расширение {file_extension}, пробуем как текстовый файл")
            return extract_text_from_text(file_bytes)
            
    except Exception as e:
        error_msg = f"Ошибка извлечения текста из {file_name}: {str(e)}"
        logger.error(error_msg)
        raise Exception(error_msg)

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Извлечение текста из PDF с улучшенной обработкой"""
    text = ""
    try:
        with pdfplumber.open(BytesIO(file_bytes)) as pdf:
            for i, page in enumerate(pdf.pages):
                try:
                    page_text = page.extract_text()
                    if page_text and page_text.strip():
                        text += f"--- Страница {i+1} ---\n{page_text}\n\n"
                    else:
                        # Альтернативный метод для страниц без текста
                        try:
                            words = page.extract_words()
                            if words:
                                words_text = " ".join([word['text'] for word in words])
                                text += f"--- Страница {i+1} (слова) ---\n{words_text}\n\n"
                        except:
                            pass
                except Exception as page_error:
                    logger.warning(f"Ошибка страницы {i+1}: {str(page_error)}")
                    text += f"--- Страница {i+1} (ошибка) ---\n[Не удалось извлечь текст]\n\n"
        
        return clean_text(text)
        
    except Exception as e:
        logger.error(f"Ошибка чтения PDF: {str(e)}")
        raise Exception(f"Ошибка чтения PDF: {str(e)}")

def extract_text_from_docx(file_bytes: bytes) -> str:
    """Извлечение текста из DOCX с несколькими методами"""
    text = ""
    
    # Метод 1: Стандартный через python-docx
    try:
        with BytesIO(file_bytes) as docx_file:
            doc = docx.Document(docx_file)
            
            # Текст из параграфов
            for para in doc.paragraphs:
                if para.text and para.text.strip():
                    text += para.text + "\n"
            
            # Текст из таблиц
            for table in doc.tables:
                for row in table.rows:
                    row_text = []
                    for cell in row.cells:
                        if cell.text and cell.text.strip():
                            row_text.append(cell.text.strip())
                    if row_text:
                        text += " | ".join(row_text) + "\n"
                        
        if text.strip():
            return clean_text(text)
            
    except Exception as e:
        logger.warning(f"Стандартный метод DOCX не сработал: {str(e)}")
        text = ""  # Сбрасываем текст для попытки альтернативного метода
    
    # Метод 2: Альтернативный через прямое чтение ZIP
    try:
        text = extract_docx_via_zip(file_bytes)
        if text.strip():
            logger.info("Успешно использован альтернативный метод для DOCX")
            return clean_text(text)
    except Exception as zip_error:
        logger.warning(f"Альтернативный метод DOCX не сработал: {str(zip_error)}")
    
    # Если оба метода не сработали
    raise Exception("Не удалось извлечь текст из DOCX файла")

def extract_docx_via_zip(file_bytes: bytes) -> str:
    """Альтернативное извлечение текста из DOCX через ZIP"""
    try:
        from zipfile import ZipFile
        import xml.etree.ElementTree as ET
        
        text = ""
        with BytesIO(file_bytes) as bio:
            with ZipFile(bio) as docx_zip:
                # Читаем основной документ
                if 'word/document.xml' in docx_zip.namelist():
                    with docx_zip.open('word/document.xml') as xml_file:
                        document_xml = xml_file.read()
                        root = ET.fromstring(document_xml)
                        
                        # Рекурсивно извлекаем текст из XML
                        for elem in root.iter():
                            if elem.text and elem.text.strip():
                                text += elem.text + " "
                            if elem.tail and elem.tail.strip():
                                text += elem.tail + " "
        
        return text
        
    except Exception as e:
        logger.error(f"Ошибка альтернативного метода DOCX: {str(e)}")
        raise

def extract_text_from_xlsx(file_bytes: bytes) -> str:
    """Извлечение текста из XLSX"""
    text = ""
    try:
        with BytesIO(file_bytes) as xlsx_file:
            workbook = openpyxl.load_workbook(xlsx_file, data_only=True, read_only=True)
            
            for sheet_name in workbook.sheetnames:
                sheet = workbook[sheet_name]
                text += f"\n=== Лист: {sheet_name} ===\n"
                
                row_count = 0
                for row in sheet.iter_rows(values_only=True):
                    row_count += 1
                    # Ограничиваем количество строк для больших файлов
                    if row_count > 10000:
                        text += "\n...[данные обрезаны из-за большого объема]...\n"
                        break
                        
                    row_text = []
                    for cell in row:
                        if cell is not None:
                            cell_text = str(cell).strip()
                            if cell_text:
                                row_text.append(cell_text)
                    if row_text:
                        text += " | ".join(row_text) + "\n"
            
            workbook.close()
        
        return clean_text(text)
        
    except Exception as e:
        logger.error(f"Ошибка чтения XLSX: {str(e)}")
        raise Exception(f"Ошибка чтения XLSX: {str(e)}")

def extract_text_from_text(file_bytes: bytes) -> str:
    """Извлечение текста из текстовых файлов и исходных кодов"""
    try:
        # Список кодировок для попыток
        encodings = ['utf-8', 'cp1251', 'windows-1251', 'iso-8859-5', 'koi8-r', 'cp866', 'utf-16-le', 'utf-16-be']
        
        for encoding in encodings:
            try:
                text = file_bytes.decode(encoding)
                if text.strip():
                    logger.info(f"Успешно декодирован в кодировке {encoding}")
                    return clean_text(text)
            except UnicodeDecodeError:
                continue
            except Exception as e:
                logger.warning(f"Ошибка в кодировке {encoding}: {str(e)}")
                continue
        
        # Последняя попытка с заменой ошибок
        try:
            text = file_bytes.decode('utf-8', errors='replace')
            logger.info("Декодирован с заменой ошибок")
            return clean_text(text)
        except Exception as e:
            logger.error(f"Не удалось декодировать файл: {str(e)}")
            return "[Не удалось декодировать текстовый файл]"
            
    except Exception as e:
        logger.error(f"Ошибка чтения текстового файла: {str(e)}")
        return f"[Ошибка чтения текстового файла: {str(e)}]"

def clean_text(text: str) -> str:
    """Очистка текста от лишних пробелов и символов"""
    if not text:
        return ""
    
    # Заменяем множественные пробелы на один
    text = re.sub(r'[ \t]+', ' ', text)
    # Заменяем 3+ переноса строк на 2
    text = re.sub(r'\n{3,}', '\n\n', text)
    # Убираем пробелы в начале и конце строк
    text = '\n'.join(line.strip() for line in text.split('\n'))
    # Убираем пробелы в начале и конце всего текста
    text = text.strip()
    
    return text