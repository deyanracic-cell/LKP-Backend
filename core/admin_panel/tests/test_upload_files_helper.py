"""
unit-тесты для модуля admin_panel/upload_files_helper.py

Запуск тестов этого класса:
python -m pytest core/admin_panel/tests/test_upload_files_helper.py --cov=core.admin_panel.upload_files_helper \
--cov-report=html --cov-report=term --cov-config=.coveragerc --junit-xml=junit.xml
"""

from unittest.mock import ANY, AsyncMock, Mock, patch

from fastapi import Request, UploadFile

from core.admin_panel.upload_files_helper import FileUploadHandler
from core.api.apps.documents.models import Documents
from core.api.apps.instructions.models import Instructions
from core.base.models import Legitimacy

# Константы для тестирования
VALID_OBJECT_ID = "507f1f77bcf86cd799439011"  # валидный ObjectId для тестов


class TestFileUploadHandlerInit:
    """
    Тесты для инициализации FileUploadHandler

    Запуск тестов этого класса:
    python -m pytest core/admin_panel/tests/test_upload_files_helper.py::TestFileUploadHandlerInit \
    --cov=core.admin_panel.upload_files_helper --cov-report=html --cov-report=term --cov-config=.coveragerc \
    --junit-xml=junit.xml
    """

    def test_init_success(self):
        """Test successful initialization of FileUploadHandler"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"

        handler = FileUploadHandler(mock_request)

        assert handler.request == mock_request
        assert handler.base_url == "http://localhost:8000"

    def test_init_with_trailing_slash(self):
        """Test initialization with trailing slash removal"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000///"

        handler = FileUploadHandler(mock_request)

        assert handler.base_url == "http://localhost:8000"

    def test_entity_type_constants(self):
        """Test entity type constants are properly defined"""
        assert FileUploadHandler.ENTITY_TYPE_INSTRUCTION == "instruction"
        assert FileUploadHandler.ENTITY_TYPE_DOCUMENT == "document"
        assert FileUploadHandler.ENTITY_TYPE_COMMERCIAL_OFFER == "commercial_offer"
        assert FileUploadHandler.ENTITY_TYPE_STANDARD_FORM == "standard_form"
        assert FileUploadHandler.ENTITY_TYPE_LEGITIMACY == "legitimacy"

    def test_file_type_constants(self):
        """Test file type constants are properly defined"""
        assert FileUploadHandler.FILE_TYPE_PDF == "pdf"
        assert FileUploadHandler.FILE_TYPE_EXCEL == "excel"
        assert FileUploadHandler.FILE_TYPE_IMAGE == "image"
        assert FileUploadHandler.FILE_TYPE_WORD == "word"
        assert FileUploadHandler.FILE_TYPE_OTHER == "other"

    def test_entity_allowed_types_mapping(self):
        """Test entity allowed types mapping is properly configured"""
        handler = FileUploadHandler(Mock(spec=Request))

        # Проверяем, что все типы сущностей имеют разрешенные типы файлов
        assert FileUploadHandler.ENTITY_TYPE_INSTRUCTION in handler.ENTITY_ALLOWED_TYPES
        assert FileUploadHandler.ENTITY_TYPE_DOCUMENT in handler.ENTITY_ALLOWED_TYPES
        assert FileUploadHandler.ENTITY_TYPE_COMMERCIAL_OFFER in handler.ENTITY_ALLOWED_TYPES
        assert FileUploadHandler.ENTITY_TYPE_STANDARD_FORM in handler.ENTITY_ALLOWED_TYPES
        assert FileUploadHandler.ENTITY_TYPE_LEGITIMACY in handler.ENTITY_ALLOWED_TYPES

        # Проверяем типы файлов для legitimacy
        legitimacy_types = handler.ENTITY_ALLOWED_TYPES[FileUploadHandler.ENTITY_TYPE_LEGITIMACY]
        assert FileUploadHandler.FILE_TYPE_PDF in legitimacy_types
        assert FileUploadHandler.FILE_TYPE_WORD in legitimacy_types
        assert FileUploadHandler.FILE_TYPE_EXCEL in legitimacy_types
        assert FileUploadHandler.FILE_TYPE_IMAGE in legitimacy_types
        assert FileUploadHandler.FILE_TYPE_OTHER in legitimacy_types


class TestProcessUpload:
    """
    Тесты для основного метода process_upload

    Запуск тестов этого класса:
    python -m pytest core/admin_panel/tests/test_upload_files_helper.py::TestProcessUpload \
    --cov=core.admin_panel.upload_files_helper --cov-report=html --cov-report=term --cov-config=.coveragerc \
    --junit-xml=junit.xml
    """

    @patch("core.admin_panel.upload_files_helper.FileUploadHandler._save_file")
    @patch("core.admin_panel.upload_files_helper.FileUploadHandler._validate_file_type")
    @patch("core.admin_panel.upload_files_helper.FileUploadHandler._get_file_type")
    @patch("core.admin_panel.upload_files_helper.FileUploadHandler._determine_entity_info")
    async def test_process_upload_success(
        self, mock_determine_entity, mock_get_file_type, mock_validate_file_type, mock_save_file
    ):
        """Test successful file upload process"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        mock_file = Mock(spec=UploadFile)
        mock_file.filename = "test.pdf"

        # Настраиваем моки
        mock_determine_entity.return_value = ("1", "legitimacy")
        mock_get_file_type.return_value = "pdf"
        mock_validate_file_type.return_value = True
        mock_save_file.return_value = ("http://localhost:8000/docs/test.pdf", "pdf")

        with patch.object(handler, "_update_entity_file_path", return_value=True) as mock_update:
            result = await handler.process_upload(mock_file, "legitimacy", "1")

            assert result["status"] == "success"
            assert result["url"] == "http://localhost:8000/docs/test.pdf"
            assert result["type"] == ".pdf"
            # Проверяем вызов с новыми параметрами (file_name, file_size, content_type)
            mock_update.assert_called_once_with(
                "legitimacy",
                "1",
                "http://localhost:8000/docs/test.pdf",
                file_name="test.pdf",
                file_size=ANY,
                content_type=ANY,
            )

    @patch("core.admin_panel.upload_files_helper.FileUploadHandler._save_file")
    @patch("core.admin_panel.upload_files_helper.FileUploadHandler._validate_file_type")
    @patch("core.admin_panel.upload_files_helper.FileUploadHandler._get_file_type")
    @patch("core.admin_panel.upload_files_helper.FileUploadHandler._determine_entity_info")
    async def test_process_upload_save_file_error(
        self, mock_determine_entity, mock_get_file_type, mock_validate_file_type, mock_save_file
    ):
        """Test handling save file error"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        mock_file = Mock(spec=UploadFile)
        mock_file.filename = "test.pdf"

        # Настраиваем моки
        mock_determine_entity.return_value = ("1", "legitimacy")
        mock_get_file_type.return_value = "pdf"
        mock_validate_file_type.return_value = True
        mock_save_file.side_effect = Exception("Disk full")

        result = await handler.process_upload(mock_file, "legitimacy", "1")

        assert result["status"] == "error"
        assert "Ошибка при сохранении файла: Disk full" in result["message"]

    @patch("core.admin_panel.upload_files_helper.FileUploadHandler._save_file")
    @patch("core.admin_panel.upload_files_helper.FileUploadHandler._validate_file_type")
    @patch("core.admin_panel.upload_files_helper.FileUploadHandler._get_file_type")
    @patch("core.admin_panel.upload_files_helper.FileUploadHandler._determine_entity_info")
    async def test_process_upload_with_new_entity_id(
        self, mock_determine_entity, mock_get_file_type, mock_validate_file_type, mock_save_file
    ):
        """Test upload process with new entity ID"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        mock_file = Mock(spec=UploadFile)
        mock_file.filename = "test.pdf"

        # Настраиваем моки
        mock_determine_entity.return_value = ("new", "legitimacy")
        mock_get_file_type.return_value = "pdf"
        mock_validate_file_type.return_value = True
        mock_save_file.return_value = ("http://localhost:8000/docs/test.pdf", "pdf")

        # Для новых сущностей _update_entity_file_path не должен вызываться
        with patch.object(handler, "_update_entity_file_path") as mock_update:
            result = await handler.process_upload(mock_file, "legitimacy", "new")

            assert result["status"] == "success"
            assert result["url"] == "http://localhost:8000/docs/test.pdf"
            mock_update.assert_not_called()


class TestDetermineEntityInfo:
    """
    Тесты для метода _determine_entity_info

    Запуск тестов этого класса:
    python -m pytest core/admin_panel/tests/test_upload_files_helper.py::TestDetermineEntityInfo \
    --cov=core.admin_panel.upload_files_helper --cov-report=html --cov-report=term --cov-config=.coveragerc \
    --junit-xml=junit.xml
    """

    def test_determine_entity_info_with_both_params(self):
        """Test entity info determination with both entity_id and entity_type"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        entity_id, entity_type = handler._determine_entity_info("1", "legitimacy", None)

        assert entity_id == "1"
        assert entity_type == "legitimacy"

    def test_determine_entity_info_with_variable_name(self):
        """Test entity info determination with variable_name"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        entity_id, entity_type = handler._determine_entity_info(None, None, "document_123")

        assert entity_id == "document_123"
        assert entity_type == handler.ENTITY_TYPE_DOCUMENT

    def test_determine_entity_info_with_instruction_variable_name(self):
        """Test entity info determination with instruction variable_name"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        entity_id, entity_type = handler._determine_entity_info(None, None, "instruction_456")

        assert entity_id == "instruction_456"
        assert entity_type == handler.ENTITY_TYPE_INSTRUCTION

    def test_determine_entity_info_with_other_variable_name(self):
        """Test entity info determination with other variable_name (defaults to instruction)"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        entity_id, entity_type = handler._determine_entity_info(None, None, "other_789")

        assert entity_id == "other_789"
        assert entity_type == handler.ENTITY_TYPE_INSTRUCTION


class TestSaveFile:
    """
    Тесты для метода _save_file

    Запуск тестов этого класса:
    python -m pytest core/admin_panel/tests/test_upload_files_helper.py::TestSaveFile \
    --cov=core.admin_panel.upload_files_helper --cov-report=html --cov-report=term --cov-config=.coveragerc \
    --junit-xml=junit.xml
    """

    @patch("core.admin_panel.upload_files_helper.DOCS_DIR", "/test/docs")
    @patch("core.admin_panel.upload_files_helper.DOCS_URL", "/docs")
    @patch("core.admin_panel.upload_files_helper.os.path.exists")
    @patch("core.admin_panel.upload_files_helper.os.makedirs")
    @patch("builtins.open", create=True)
    async def test_save_file_success(self, mock_open, mock_makedirs, mock_exists):
        """Test successful file saving"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000"
        handler = FileUploadHandler(mock_request)

        mock_file = Mock(spec=UploadFile)
        mock_file.filename = "test_document.pdf"
        mock_file.read = AsyncMock(return_value=b"PDF content")

        mock_exists.return_value = True  # директория существует
        mock_file_handle = Mock()
        mock_open.return_value.__enter__.return_value = mock_file_handle

        url, extension = await handler._save_file(mock_file)

        assert url == "http://localhost:8000/docs/test_document.pdf"
        assert extension == "pdf"
        mock_file_handle.write.assert_called_once_with(b"PDF content")

    @patch("core.admin_panel.upload_files_helper.DOCS_DIR", "/test/docs")
    @patch("core.admin_panel.upload_files_helper.DOCS_URL", "/docs")
    @patch("core.admin_panel.upload_files_helper.os.path.exists")
    @patch("core.admin_panel.upload_files_helper.os.makedirs")
    @patch("builtins.open", create=True)
    async def test_save_file_create_directory(self, mock_open, mock_makedirs, mock_exists):
        """Test file saving with directory creation"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000"
        handler = FileUploadHandler(mock_request)

        mock_file = Mock(spec=UploadFile)
        mock_file.filename = "test.pdf"
        mock_file.read = AsyncMock(return_value=b"content")

        mock_exists.return_value = False  # директория не существует
        mock_file_handle = Mock()
        mock_open.return_value.__enter__.return_value = mock_file_handle

        await handler._save_file(mock_file)

        mock_makedirs.assert_called_once_with("/test/docs", exist_ok=True)

    @patch("core.admin_panel.upload_files_helper.DOCS_DIR", "/test/docs")
    @patch("core.admin_panel.upload_files_helper.os.path.exists")
    @patch("builtins.open", create=True)
    async def test_save_file_no_extension(self, mock_open, mock_exists):
        """Test file saving without extension"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000"
        handler = FileUploadHandler(mock_request)

        mock_file = Mock(spec=UploadFile)
        mock_file.filename = "test_file_no_extension"
        mock_file.read = AsyncMock(return_value=b"content")

        mock_exists.return_value = True
        mock_file_handle = Mock()
        mock_open.return_value.__enter__.return_value = mock_file_handle

        url, extension = await handler._save_file(mock_file)

        assert extension == ""


class TestGetFileType:
    """
    Тесты для метода _get_file_type

    Запуск тестов этого класса:
    python -m pytest core/admin_panel/tests/test_upload_files_helper.py::TestGetFileType \
    --cov=core.admin_panel.upload_files_helper --cov-report=html --cov-report=term --cov-config=.coveragerc \
    --junit-xml=junit.xml
    """

    def test_get_file_type_pdf(self):
        """Test PDF file type detection"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        mock_file = Mock(spec=UploadFile)
        mock_file.filename = "document.pdf"
        mock_file.content_type = "application/pdf"

        file_type = handler._get_file_type(mock_file)

        assert file_type == handler.FILE_TYPE_PDF

    def test_get_file_type_excel(self):
        """Test Excel file type detection"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        mock_file = Mock(spec=UploadFile)
        mock_file.filename = "spreadsheet.xlsx"
        mock_file.content_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

        file_type = handler._get_file_type(mock_file)

        assert file_type == handler.FILE_TYPE_EXCEL

    def test_get_file_type_image(self):
        """Test image file type detection"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        mock_file = Mock(spec=UploadFile)
        mock_file.filename = "photo.jpg"
        mock_file.content_type = "image/jpeg"

        file_type = handler._get_file_type(mock_file)

        assert file_type == handler.FILE_TYPE_IMAGE

    def test_get_file_type_word(self):
        """Test Word file type detection"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        mock_file = Mock(spec=UploadFile)
        mock_file.filename = "document.docx"
        mock_file.content_type = "application/msword"

        file_type = handler._get_file_type(mock_file)

        assert file_type == handler.FILE_TYPE_WORD

    def test_get_file_type_other(self):
        """Test other file type detection"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        mock_file = Mock(spec=UploadFile)
        mock_file.filename = "archive.zip"
        mock_file.content_type = "application/zip"

        file_type = handler._get_file_type(mock_file)

        assert file_type == handler.FILE_TYPE_OTHER


class TestValidateFileType:
    """
    Тесты для метода _validate_file_type

    Запуск тестов этого класса:
    python -m pytest core/admin_panel/tests/test_upload_files_helper.py::TestValidateFileType \
    --cov=core.admin_panel.upload_files_helper --cov-report=html --cov-report=term --cov-config=.coveragerc \
    --junit-xml=junit.xml
    """

    def test_validate_file_type_legitimacy_pdf_allowed(self):
        """Test PDF file validation for legitimacy entity"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        is_valid = handler._validate_file_type("pdf", "legitimacy")

        assert is_valid is True

    def test_validate_file_type_instruction_pdf_allowed(self):
        """Test PDF file validation for instruction entity"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        is_valid = handler._validate_file_type("pdf", "instruction")

        assert is_valid is True

    def test_validate_file_type_commercial_offer_excel_not_allowed(self):
        """Test Excel file validation for commercial_offer entity (should not be allowed)"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        is_valid = handler._validate_file_type("excel", "commercial_offer")

        assert is_valid is False

    def test_validate_file_type_unknown_entity_type_allows_all(self):
        """Test file validation for unknown entity type (should allow all)"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        is_valid = handler._validate_file_type("pdf", "unknown_entity")

        assert is_valid is True

    def test_validate_file_type_empty_entity_type_allows_all(self):
        """Test file validation for empty entity type (should allow all)"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        is_valid = handler._validate_file_type("pdf", "")

        assert is_valid is True


class TestUpdateEntityMethods:
    """
    Тесты для методов обновления сущностей

    Запуск тестов этого класса:
    python -m pytest core/admin_panel/tests/test_upload_files_helper.py::TestUpdateEntityMethods \
    --cov=core.admin_panel.upload_files_helper --cov-report=html --cov-report=term --cov-config=.coveragerc \
    --junit-xml=junit.xml
    """

    @patch("core.admin_panel.upload_files_helper.engine")
    async def test_update_legitimacy_success(self, mock_engine):
        """Test successful legitimacy update with attachments"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        mock_legitimacy = Mock(spec=Legitimacy)
        mock_legitimacy.attachments = []  # Инициализируем пустой список для attachments
        mock_engine.find_one = AsyncMock(return_value=mock_legitimacy)
        mock_engine.save = AsyncMock(return_value=None)

        result = await handler._update_legitimacy(
            VALID_OBJECT_ID, "/path/to/file.pdf", file_name="test.pdf", file_size=1024, content_type="application/pdf"
        )

        assert result is True
        # Проверяем, что файл добавлен в attachments (новое поведение)
        assert len(mock_legitimacy.attachments) == 1
        assert mock_legitimacy.attachments[0]["file_url"] == "/path/to/file.pdf"
        assert mock_legitimacy.attachments[0]["file_name"] == "test.pdf"
        mock_engine.save.assert_called_once_with(mock_legitimacy)

    @patch("core.admin_panel.upload_files_helper.engine")
    async def test_update_legitimacy_not_found(self, mock_engine):
        """Test legitimacy update when entity not found"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        mock_engine.find_one = AsyncMock(return_value=None)

        result = await handler._update_legitimacy("999", "/path/to/file.pdf")

        assert result is False

    @patch("core.admin_panel.upload_files_helper.engine")
    async def test_update_legitimacy_database_error(self, mock_engine):
        """Test legitimacy update with database error"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        mock_legitimacy = Mock(spec=Legitimacy)
        mock_engine.find_one = AsyncMock(return_value=mock_legitimacy)
        mock_engine.save = AsyncMock(side_effect=Exception("Database error"))

        result = await handler._update_legitimacy("1", "/path/to/file.pdf")

        assert result is False

    @patch("core.admin_panel.upload_files_helper.engine")
    async def test_update_documents_not_found(self, mock_engine):
        """Test document update when entity not found"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        mock_engine.find_one = AsyncMock(return_value=None)

        result = await handler._update_documents("999", "/path/to/file.pdf")

        assert result is False

    @patch("core.admin_panel.upload_files_helper.engine")
    async def test_update_documents_database_error(self, mock_engine):
        """Test document update with database error"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        mock_document = Mock(spec=Documents)
        mock_document.attachments = []
        mock_engine.find_one = AsyncMock(return_value=mock_document)
        mock_engine.save = AsyncMock(side_effect=Exception("Database error"))

        result = await handler._update_documents("1", "/path/to/file.pdf")

        assert result is False

    @patch("core.admin_panel.upload_files_helper.engine")
    async def test_update_documents_none_attachments(self, mock_engine):
        """Test document update when attachments is None"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        mock_document = Mock(spec=Documents)
        mock_document.attachments = None  # None вместо списка
        mock_engine.find_one = AsyncMock(return_value=mock_document)
        mock_engine.save = AsyncMock(return_value=None)

        result = await handler._update_documents(
            "1", "/path/to/file.pdf", file_name="test.pdf", file_size=2048, content_type="application/pdf"
        )

        assert result is True
        # Проверяем, что attachments инициализирован и файл добавлен
        assert mock_document.attachments is not None
        assert len(mock_document.attachments) == 1
        assert mock_document.attachments[0]["file_name"] == "test.pdf"

    @patch("core.admin_panel.upload_files_helper.engine")
    async def test_update_documents_multiple_attachments(self, mock_engine):
        """Test document update with multiple attachments"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        mock_document = Mock(spec=Documents)
        mock_document.attachments = [
            {
                "file_url": "/path/to/old_file.pdf",
                "file_name": "old_file.pdf",
                "uploaded_at": "2025-01-01T00:00:00",
                "file_size": 1024,
                "content_type": "application/pdf",
            }
        ]
        mock_engine.find_one = AsyncMock(return_value=mock_document)
        mock_engine.save = AsyncMock(return_value=None)

        result = await handler._update_documents(
            "1", "/path/to/new_file.pdf", file_name="new_file.pdf", file_size=3072, content_type="application/pdf"
        )

        assert result is True
        # Проверяем, что новый файл добавлен к существующим
        assert len(mock_document.attachments) == 2
        assert mock_document.attachments[0]["file_name"] == "old_file.pdf"
        assert mock_document.attachments[1]["file_name"] == "new_file.pdf"
        assert mock_document.attachments[1]["file_size"] == 3072

    @patch("core.admin_panel.upload_files_helper.engine")
    async def test_update_documents_success(self, mock_engine):
        """Test successful document update with attachments"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        mock_document = Mock(spec=Documents)
        mock_document.attachments = []  # Инициализируем пустой список для attachments
        mock_engine.find_one = AsyncMock(return_value=mock_document)
        mock_engine.save = AsyncMock(return_value=None)

        result = await handler._update_documents(
            "1", "/path/to/file.pdf", file_name="test.pdf", file_size=1024, content_type="application/pdf"
        )

        assert result is True
        # Проверяем, что файл добавлен в attachments (новое поведение)
        assert len(mock_document.attachments) == 1
        assert mock_document.attachments[0]["file_url"] == "/path/to/file.pdf"
        assert mock_document.attachments[0]["file_name"] == "test.pdf"
        mock_engine.save.assert_called_once_with(mock_document)

    @patch("core.admin_panel.upload_files_helper.engine")
    async def test_update_instruction_success(self, mock_engine):
        """Test successful instruction update"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        mock_instruction = Mock(spec=Instructions)
        mock_engine.find_one = AsyncMock(return_value=mock_instruction)
        mock_engine.save = AsyncMock(return_value=None)

        result = await handler._update_instruction("1", "/path/to/file.pdf")

        assert result is True
        assert mock_instruction.path == "/path/to/file.pdf"  # Note: instructions use 'path', not 'file_path'
        mock_engine.save.assert_called_once_with(mock_instruction)


class TestUpdateEntityFilePathRouter:
    """
    Тесты для метода _update_entity_file_path (роутер)

    Запуск тестов этого класса:
    python -m pytest core/admin_panel/tests/test_upload_files_helper.py::TestUpdateEntityFilePathRouter \
    --cov=core.admin_panel.upload_files_helper --cov-report=html --cov-report=term --cov-config=.coveragerc \
    --junit-xml=junit.xml
    """

    async def test_update_entity_file_path_legitimacy(self):
        """Test entity file path update router for legitimacy with metadata"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        with patch.object(handler, "_update_legitimacy", return_value=True) as mock_update:
            result = await handler._update_entity_file_path("legitimacy", "1", "/path/to/file.pdf")

            assert result is True
            # Для legitimacy передаются дополнительные параметры (пустые по умолчанию)
            mock_update.assert_called_once_with("1", "/path/to/file.pdf", "", 0, "")

    async def test_update_entity_file_path_document(self):
        """Test entity file path update router for document with metadata"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        with patch.object(handler, "_update_documents", return_value=True) as mock_update:
            result = await handler._update_entity_file_path("document", "1", "/path/to/file.pdf")

            assert result is True
            # Для document передаются дополнительные параметры (пустые по умолчанию)
            mock_update.assert_called_once_with("1", "/path/to/file.pdf", "", 0, "")

    async def test_update_entity_file_path_instruction(self):
        """Test entity file path update router for instruction"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        with patch.object(handler, "_update_instruction", return_value=True) as mock_update:
            result = await handler._update_entity_file_path("instruction", "1", "/path/to/file.pdf")

            assert result is True
            mock_update.assert_called_once_with("1", "/path/to/file.pdf")

    async def test_update_entity_file_path_unknown_entity_type(self):
        """Test entity file path update router for unknown entity type"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        result = await handler._update_entity_file_path("unknown_type", "1", "/path/to/file.pdf")

        assert result is False

    async def test_update_entity_file_path_new_entity_id(self):
        """Test entity file path update with new entity ID"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        result = await handler._update_entity_file_path("legitimacy", "new", "/path/to/file.pdf")

        assert result is False

    async def test_update_entity_file_path_undefined_entity_id(self):
        """Test entity file path update with undefined entity ID"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        result = await handler._update_entity_file_path("legitimacy", "undefined", "/path/to/file.pdf")

        assert result is False

    async def test_update_entity_file_path_empty_entity_id(self):
        """Test entity file path update with empty entity ID"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        result = await handler._update_entity_file_path("legitimacy", "", "/path/to/file.pdf")

        assert result is False


class TestFormatResponse:
    """
    Тесты для метода _format_response

    Запуск тестов этого класса:
    python -m pytest core/admin_panel/tests/test_upload_files_helper.py::TestFormatResponse \
    --cov=core.admin_panel.upload_files_helper --cov-report=html --cov-report=term --cov-config=.coveragerc \
    --junit-xml=junit.xml
    """

    def test_format_response_success(self):
        """Test successful response formatting"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        response = handler._format_response("/docs/test.pdf", "pdf")

        assert response["status"] == "success"
        assert response["resultCode"] == 0
        assert response["url"] == "/docs/test.pdf"
        assert response["path"] == "/docs/test.pdf"
        assert response["type"] == ".pdf"

    def test_format_response_error(self):
        """Test error response formatting"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        response = handler._format_response("", "", "error", "File upload failed")

        assert response["status"] == "error"
        assert response["resultCode"] == 1
        assert response["message"] == "File upload failed"
        assert response["messages"] == "File upload failed"
        assert response["url"] == ""
        assert response["type"] == "."  # пустой file_type возвращает "."

    def test_format_response_other_file_type(self):
        """Test response formatting for other file type"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        response = handler._format_response("/docs/test.zip", "other")

        assert response["type"] == ""  # other type should return empty string

    def test_format_response_empty_file_type(self):
        """Test response formatting with empty file type"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        response = handler._format_response("/docs/test", "", "error", "Test error")

        assert response["status"] == "error"
        assert response["resultCode"] == 1
        assert response["type"] == "."  # пустой file_type возвращает "."


class TestEnsureUploadDirExists:
    """
    Тесты для метода _ensure_upload_dir_exists

    Запуск тестов этого класса:
    python -m pytest core/admin_panel/tests/test_upload_files_helper.py::TestEnsureUploadDirExists \
    --cov=core.admin_panel.upload_files_helper --cov-report=html --cov-report=term --cov-config=.coveragerc \
    --junit-xml=junit.xml
    """

    @patch("core.admin_panel.upload_files_helper.DOCS_DIR", "/test/docs")
    @patch("core.admin_panel.upload_files_helper.os.path.exists")
    @patch("core.admin_panel.upload_files_helper.os.makedirs")
    async def test_ensure_upload_dir_exists_directory_exists(self, mock_makedirs, mock_exists):
        """Test when upload directory already exists"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        mock_exists.return_value = True

        await handler._ensure_upload_dir_exists()

        mock_makedirs.assert_not_called()

    @patch("core.admin_panel.upload_files_helper.DOCS_DIR", "/test/docs")
    @patch("core.admin_panel.upload_files_helper.os.path.exists")
    @patch("core.admin_panel.upload_files_helper.os.makedirs")
    async def test_ensure_upload_dir_exists_create_directory(self, mock_makedirs, mock_exists):
        """Test creation of upload directory"""
        mock_request = Mock(spec=Request)
        mock_request.base_url = "http://localhost:8000/"
        handler = FileUploadHandler(mock_request)

        mock_exists.return_value = False

        await handler._ensure_upload_dir_exists()

        mock_makedirs.assert_called_once_with("/test/docs", exist_ok=True)
