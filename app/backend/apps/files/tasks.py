import logging
import os
import tempfile
from io import BytesIO
from celery import shared_task
from django.conf import settings
from .models import UploadedFile

logger = logging.getLogger('neuroshlyuz')

if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter('%(levelname)s - %(name)s - %(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.setLevel(logging.DEBUG)

logger.info("Логгер neuroshlyuz инициализирован")  

try:
    import pdfplumber
    PDF_SUPPORT = True
except ImportError:
    PDF_SUPPORT = False
    logger.warning("pdfplumber не установлен - PDF файлы не будут поддерживаться")

try:
    import docx
    DOCX_SUPPORT = True
except ImportError:
    DOCX_SUPPORT = False
    logger.warning("python-docx не установлен - DOCX файлы не будут поддерживаться")

try:
    import openpyxl
    XLSX_SUPPORT = True
except ImportError:
    XLSX_SUPPORT = False
    logger.warning("openpyxl не установлен - XLSX файлы не будут поддерживаться")

@shared_task(bind=True, max_retries=3)
def extract_text_from_file(self, file_id):
    logger.info(f"СТАРТ ЗАДАЧИ ДЛЯ ФАЙЛА {file_id}")
    
    try:
        file_obj = UploadedFile.objects.get(id=file_id)
        logger.info(f"Файл найден: {file_obj.original_name}")
        
        if file_obj.text_extraction_status == 'processing':
            logger.info("Файл уже в обработке, пропускаем")
            return {"status": "already_processing"}
        
        file_obj.text_extraction_status = 'processing'
        file_obj.save(update_fields=['text_extraction_status'])
        
        file_content = None
        
        if file_obj.file and hasattr(file_obj.file, 'path'):
            file_path = file_obj.file.path
            logger.info(f"Пробуем прямой путь: {file_path}")
            try:
                with open(file_path, 'rb') as f:
                    file_content = f.read()
                logger.info(f"Файл прочитан по прямому пути: {len(file_content)} байт")
            except FileNotFoundError:
                logger.warning(f"Файл не найден по прямому пути: {file_path}")
                file_content = None
        
        if file_content is None and file_obj.file:
            try:
                file_content = file_obj.file.read()
                logger.info(f"Файл прочитан через file.read(): {len(file_content)} байт")
            except Exception as e:
                logger.error(f"Ошибка чтения через file.read(): {e}")
                file_content = None
        
        if file_content is None and file_obj.file:
            try:
                import urllib.parse
                file_url = file_obj.file.url
                relative_path = urllib.parse.unquote(file_url.replace('/media/', ''))
                media_root = getattr(settings, 'MEDIA_ROOT', '/app/media')
                alternative_path = os.path.join(media_root, relative_path)
                
                logger.info(f"Пробуем альтернативный путь: {alternative_path}")
                with open(alternative_path, 'rb') as f:
                    file_content = f.read()
                logger.info(f"Файл прочитан по альтернативному пути: {len(file_content)} байт")
            except Exception as e:
                logger.error(f"Ошибка чтения по альтернативному пути: {e}")
        
        if file_content is None and file_obj.file:
            try:
                media_root = getattr(settings, 'MEDIA_ROOT', '/app/media')
                filename = os.path.basename(file_obj.file.name)
                
                for root, dirs, files in os.walk(media_root):
                    if filename in files:
                        found_path = os.path.join(root, filename)
                        logger.info(f"Найден файл по имени: {found_path}")
                        with open(found_path, 'rb') as f:
                            file_content = f.read()
                        logger.info(f"Файл прочитан по найденному пути: {len(file_content)} байт")
                        break
            except Exception as e:
                logger.error(f"Ошибка поиска файла по имени: {e}")
        
        if file_content is None:
            error_msg = "Не удалось прочитать файл ни одним из способов"
            logger.error(error_msg)
            file_obj.text_extraction_status = 'failed'
            file_obj.extracted_text = f"[ОШИБКА: {error_msg}]"
            file_obj.save()
            return {"status": "failed", "error": error_msg}
        
        if len(file_content) > 50 * 1024 * 1024:  
            error_msg = f"Файл слишком большой: {len(file_content)} байт"
            logger.error(error_msg)
            file_obj.text_extraction_status = 'failed'
            file_obj.extracted_text = f"[ОШИБКА: {error_msg}]"
            file_obj.save()
            return {"status": "failed", "error": error_msg}
        
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file_obj.original_name)[1]) as tmp_file:
            tmp_file.write(file_content)
            tmp_file_path = tmp_file.name
        
        try:
            file_extension = os.path.splitext(file_obj.original_name)[1].lower().replace('.', '')
            logger.info(f"Расширение файла: {file_extension}")
            
            text = ""
            
            if file_extension == 'pdf' and PDF_SUPPORT:
                logger.info("Извлекается текст из PDF")
                text = extract_text_from_pdf(tmp_file_path)
                
            elif file_extension in ['docx', 'doc'] and DOCX_SUPPORT:
                logger.info("Извлекается текст из DOCX")
                text = extract_text_from_docx(tmp_file_path)
                
            elif file_extension in ['xlsx', 'xls'] and XLSX_SUPPORT:
                logger.info("Извлекается текст из XLSX")
                text = extract_text_from_xlsx(tmp_file_path)
                
            elif file_extension in ['txt', 'ts', 'js', 'py', 'html', 'css', 'json', 'xml']:
                logger.info(f"Извлекается текст из {file_extension.upper()}")
                text = extract_text_from_text_file(tmp_file_path)
                
            else:
                logger.warning(f"Неизвестное расширение {file_extension}, пробуем как текстовый")
                text = extract_text_from_text_file(tmp_file_path)
            
            original_length = len(text) if text else 0
            
            if text and text.strip():
                text = smart_truncate_text(text)
                truncated_length = len(text)
                
                logger.info(f"Текст извлечен: {original_length} символов")
                if original_length != truncated_length:
                    logger.info(f"Текст обрезан для AI: {original_length} -> {truncated_length} символов")
                
                logger.info(f"Превью текста: {text[:200]}...")
            else:
                logger.warning("Текст не извлечен или пустой")
                text = "[Текст не удалось извлечь]"
            
            file_obj.extracted_text = text
            file_obj.text_extraction_status = 'completed'
            file_obj.save(update_fields=['extracted_text', 'text_extraction_status'])
            
            return {
                "status": "completed",
                "text_length": len(text),
                "was_truncated": original_length != len(text),
                "file_size": len(file_content)
            }
            
        finally:
            try:
                os.unlink(tmp_file_path)
                logger.info("Временный файл удален")
            except Exception as cleanup_error:
                logger.warning(f"Ошибка удаления временного файла: {cleanup_error}")
                
    except Exception as e:
        logger.error(f"КРИТИЧЕСКАЯ ОШИБКА в задаче: {str(e)}", exc_info=True)
        
        try:
            file_obj = UploadedFile.objects.get(id=file_id)
            file_obj.text_extraction_status = 'failed'
            file_obj.save(update_fields=['text_extraction_status'])
        except Exception as save_error:
            logger.error(f"Ошибка сохранения статуса: {save_error}")
        
        if isinstance(e, (TimeoutError, ConnectionError)) and self.request.retries < self.max_retries:
            wait_time = 60 * (2 ** self.request.retries)
            logger.info(f"Повторная попытка через {wait_time} сек")
            raise self.retry(exc=e, countdown=wait_time)
        
        return {"status": "failed", "error": str(e)}

def smart_truncate_text(text, max_chars=40000):
    """
    Умное обрезание текста для AI моделей
    """
    if not text or len(text) <= max_chars:
        return text
    
    cut_position = text[:max_chars].rfind('. ')
    if cut_position == -1:
        cut_position = text[:max_chars].rfind('\n\n')
    if cut_position == -1:
        cut_position = text[:max_chars].rfind('\n')
    if cut_position == -1:
        cut_position = max_chars
    
    truncated = text[:cut_position + 1] if cut_position > 0 else text[:max_chars]
    
    truncated += f"\n\n[ВНИМАНИЕ: Документ был сокращен с {len(text)} до {len(truncated)} символов "
    truncated += "из-за ограничений AI модели. Рекомендуется разбить большой документ на части.]"
    
    return truncated
def determine_file_type(file_path, extension):
    
    text_extensions = ['txt', 'ts', 'js', 'py', 'java', 'cpp', 'c', 'h', 'html', 'css', 'xml', 'json', 'csv', 'md', 'log']
    if extension in text_extensions:
        return extension
    
    if extension in ['pdf']:
        return 'pdf'
    elif extension in ['docx', 'doc']:
        return 'docx'
    elif extension in ['xlsx', 'xls']:
        return 'xlsx'
    
    try:
        import magic
        mime = magic.Magic(mime=True)
        file_type = mime.from_file(file_path)
        
        logger.debug(f"MIME тип для {file_path}: {file_type}")
        
        if 'pdf' in file_type:
            return 'pdf'
        elif 'word' in file_type.lower() or 'officedocument.word' in file_type:
            return 'docx'
        elif 'excel' in file_type.lower() or 'spreadsheet' in file_type:
            return 'xlsx'
        elif 'text' in file_type.lower():
            return 'txt'
        else:
            return extension
            
    except ImportError:
        logger.warning("Библиотека python-magic не установлена, используем расширение файла")
        return extension
    except Exception as e:
        logger.error(f"Ошибка определения типа файла {file_path}: {str(e)}")
        return extension

def extract_text_from_pdf(file_path):
    """Извлечение текста из PDF"""
    text = ""
    try:
        with pdfplumber.open(file_path) as pdf:
            for i, page in enumerate(pdf.pages):
                try:
                    page_text = page.extract_text()
                    if page_text and page_text.strip():
                        text += f"--- Страница {i+1} ---\n{page_text}\n\n"
                    else:
                        try:
                            page_text = page.extract_words()
                            if page_text:
                                words_text = " ".join([word['text'] for word in page_text])
                                text += f"--- Страница {i+1} (слова) ---\n{words_text}\n\n"
                        except:
                            pass
                except Exception as page_error:
                    logger.warning(f"Ошибка извлечения текста со страницы {i+1}: {str(page_error)}")
                    text += f"--- Страница {i+1} (ошибка) ---\n[Не удалось извлечь текст]\n\n"
                    
    except Exception as e:
        logger.error(f"Ошибка извлечения текста из PDF {file_path}: {str(e)}")
        raise
    
    return text.strip()

def extract_text_from_docx(file_path):
    text = ""
    try:
        logger.info(f"Чтение DOCX файла: {file_path}")
        doc = docx.Document(file_path)
        logger.info("DOCX файл успешно открыт")
        
        for i, para in enumerate(doc.paragraphs):
            if para.text and para.text.strip():
                text += para.text.strip() + "\n"
        
        logger.info(f"Извлечено {len(doc.paragraphs)} параграфов")
        
        table_count = 0
        for table in doc.tables:
            table_count += 1
            for row in table.rows:
                row_text = []
                for cell in row.cells:
                    if cell.text and cell.text.strip():
                        row_text.append(cell.text.strip())
                if row_text:
                    text += " | ".join(row_text) + "\n"
        
        logger.info(f"Обработано {table_count} таблиц")
        logger.info(f"Общий размер текста: {len(text)} символов")
        
    except Exception as e:
        logger.error(f"Ошибка извлечения текста из DOCX {file_path}: {str(e)}", exc_info=True)
        raise
    
    return text.strip()
def extract_text_from_docx_alternative(file_path):
    """Альтернативный метод извлечения текста из DOCX через прямое чтение ZIP"""
    try:
        from zipfile import ZipFile
        import xml.etree.ElementTree as ET
        
        text = ""
        with ZipFile(file_path, 'r') as docx_zip:
            if 'word/document.xml' in docx_zip.namelist():
                document_xml = docx_zip.read('word/document.xml')
                root = ET.fromstring(document_xml)
                
                ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
                
                for elem in root.iter():
                    if elem.text and elem.text.strip():
                        text += elem.text + " "
                    if elem.tail and elem.tail.strip():
                        text += elem.tail + " "
        
        return text
        
    except Exception as e:
        logger.error(f"Ошибка альтернативного метода DOCX: {str(e)}")
        raise

def convert_docx_to_text_via_libreoffice(file_path):
    try:
        import subprocess
        import tempfile
        
        with tempfile.TemporaryDirectory() as temp_dir:
            result = subprocess.run([
                'libreoffice', '--headless', '--convert-to', 'txt:Text', 
                '--outdir', temp_dir, file_path
            ], capture_output=True, text=True, timeout=60)
            
            if result.returncode == 0:
                base_name = os.path.splitext(os.path.basename(file_path))[0]
                txt_file = os.path.join(temp_dir, base_name + '.txt')
                
                if os.path.exists(txt_file):
                    with open(txt_file, 'r', encoding='utf-8') as f:
                        return f.read()
        
        return ""
        
    except Exception as e:
        logger.error(f"Ошибка конвертации через LibreOffice: {str(e)}")
        return ""

def extract_text_from_xlsx(file_path):
    text = ""
    try:
        workbook = openpyxl.load_workbook(file_path, data_only=True, read_only=True)
        
        for sheet_name in workbook.sheetnames:
            sheet = workbook[sheet_name]
            text += f"\n=== Лист: {sheet_name} ===\n"
            
            row_count = 0
            for row in sheet.iter_rows(values_only=True):
                row_count += 1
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
        
    except Exception as e:
        logger.error(f"Ошибка извлечения текста из XLSX {file_path}: {str(e)}")
        raise
    
    return text.strip()

def extract_text_from_text_file(file_path):
    try:
        encodings = ['utf-8', 'cp1251', 'windows-1251', 'iso-8859-5', 'koi8-r', 'cp866', 'utf-16-le', 'utf-16-be']
        
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    content = f.read()
                    if content.strip():
                        logger.info(f"Успешно прочитан файл {file_path} в кодировке {encoding}")
                        return content
                    else:
                        return "[Файл не содержит текста]" 
            except UnicodeDecodeError:
                continue
            except Exception as e:
                logger.warning(f"Ошибка при чтении файла {file_path} в кодировке {encoding}: {str(e)}")
                continue
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                content = f.read()
                logger.info(f"Прочитан файл {file_path} с заменой ошибок")
                return content
        except Exception as e:
            logger.error(f"Не удалось прочитать файл {file_path} даже с заменой ошибок: {str(e)}")
            return f"[Ошибка чтения файла: {str(e)}]"
            
    except Exception as e:
        logger.error(f"Критическая ошибка при чтении текстового файла {file_path}: {str(e)}")
        return f"[Критическая ошибка: {str(e)}]"