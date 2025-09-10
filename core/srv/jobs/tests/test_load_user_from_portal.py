"""Unit-тесты для load_user__from_portal.py.

Запуск:
    python -m pytest core/srv/jobs/tests/test_load_user_from_portal.py -v

Запуск с отчетом о покрытии:
    python -m pytest core/srv/jobs/tests/test_load_user_from_portal.py --cov=core/srv/jobs --cov-report=html --cov-report=term --cov-config=.coveragerc --junit-xml=junit.xml
"""

import pytest
import xml.etree.ElementTree as ET
from unittest.mock import patch, MagicMock

from core.srv.jobs.load_user__from_portal import (
    run_load_user_from_portal,
    read_items,
    set_email_read,
    pars_manager,
    load_user
)
class TestLoadUserFromPortal:
    """Unit-тесты для load_user__from_portal.py.
    
    Запуск тестов этого класса:
    python -m pytest core/srv/jobs/tests/test_load_user_from_portal.py::TestLoadUserFromPortal --cov=core/srv/jobs --cov-report=html --cov-report=term --cov-config=.coveragerc --junit-xml=junit.xml
    """

    @pytest.mark.asyncio
    async def test_set_email_read_success(self):
        """Тест успешной пометки email как прочитанного."""
        mock_item = MagicMock()
        mock_item.is_read = False

        result = await set_email_read(mock_item)

        assert result is True
        assert mock_item.is_read is True

    @pytest.mark.asyncio
    async def test_set_email_read_exception(self):
        """Тест обработки исключения при пометке email."""
        mock_item = MagicMock()
        # Симулируем исключение при установке is_read
        type(mock_item).is_read = PropertyMock(side_effect=Exception("Test error"))

        with patch('builtins.print'):  # Подавляем print
            result = await set_email_read(mock_item)

        assert result is False

    @pytest.mark.asyncio
    async def test_read_items_success(self, mock_email_account):
        """Тест успешного чтения email элементов."""
        expected_items = [MagicMock(), MagicMock()]
        mock_filtered_ordered = MagicMock()
        mock_filtered_ordered.__getitem__.return_value = expected_items
        mock_email_account.inbox.filter.return_value.order_by.return_value = mock_filtered_ordered

        result = await read_items(mock_email_account)

        assert result == expected_items
        mock_email_account.inbox.filter.assert_called_once_with(is_read=False)

    @pytest.mark.asyncio
    async def test_read_items_exception(self, mock_email_account):
        """Тест обработки исключения при чтении email."""
        mock_email_account.inbox.filter.side_effect = Exception("Connection error")

        with patch('builtins.print'):  # Подавляем print
            result = await read_items(mock_email_account)

        assert result is None

    def test_load_user_with_children(self):
        """Тест функции load_user с дочерними элементами."""
        xml_content = '<root><child1 attr="value1"/><child2 attr="value2"/></root>'
        root_node = ET.fromstring(xml_content)

        # Просто проверяем, что функция выполняется без ошибок
        with patch('builtins.print'):  # Подавляем print
            load_user(root_node)

    def test_pars_manager_with_catalog_tag(self):
        """Тест функции pars_manager с catalog тегом."""
        xml_content = '''<?xml version="1.0"?>
        <catalog xmlns:urn="urn:oasis:names:tc:entity:xmlns:xml:catalog">
            <delegatePublic heading="test" publicIdStartString="test123"/>
        </catalog>'''
        root_node = ET.fromstring(xml_content)

        # Просто проверяем, что функция выполняется без ошибок
        with patch('builtins.print'):  # Подавляем print
            pars_manager(root_node)

    def test_pars_manager_without_catalog_namespace(self):
        """Тест функции pars_manager без catalog namespace."""
        xml_content = '<root><item>test</item></root>'
        root_node = ET.fromstring(xml_content)

        # Просто проверяем, что функция выполняется без ошибок
        with patch('builtins.print'):  # Подавляем print
            pars_manager(root_node)

    @pytest.mark.asyncio
    @patch('core.srv.jobs.load_user__from_portal.Account')
    @patch('core.srv.jobs.load_user__from_portal.Credentials')
    async def test_run_load_user_from_portal_success(self, mock_credentials, mock_account, sample_email_item, sample_xml_attachment):
        """Тест успешного выполнения основной функции."""
        sample_email_item.attachments = [sample_xml_attachment]
        mock_account_instance = MagicMock()
        mock_account.return_value = mock_account_instance
        
        with patch('core.srv.jobs.load_user__from_portal.read_items', return_value=[sample_email_item]):
            with patch('core.srv.jobs.load_user__from_portal.set_email_read', return_value=True):
                with patch('builtins.print'):  # Подавляем print

                    await run_load_user_from_portal()

                    mock_credentials.assert_called_once()
                    mock_account.assert_called_once()

    @pytest.mark.asyncio
    @patch('core.srv.jobs.load_user__from_portal.Account')
    @patch('core.srv.jobs.load_user__from_portal.Credentials')
    async def test_run_load_user_from_portal_no_items(self, mock_credentials, mock_account):
        """Тест выполнения функции когда нет email элементов."""
        mock_account_instance = MagicMock()
        mock_account.return_value = mock_account_instance
        
        with patch('core.srv.jobs.load_user__from_portal.read_items', return_value=None):
            with patch('builtins.print'):  # Подавляем print

                await run_load_user_from_portal()

                mock_credentials.assert_called_once()
                mock_account.assert_called_once()

    @pytest.mark.asyncio
    @patch('core.srv.jobs.load_user__from_portal.Account')
    @patch('core.srv.jobs.load_user__from_portal.Credentials')
    async def test_run_load_user_from_portal_with_non_xml_attachment(self, mock_credentials, mock_account, sample_email_item):
        """Тест обработки вложений не являющихся XML."""
        non_xml_attachment = MagicMock()
        non_xml_attachment.content_type = "application/pdf"
        sample_email_item.attachments = [non_xml_attachment]
        
        mock_account_instance = MagicMock()
        mock_account.return_value = mock_account_instance
        
        with patch('core.srv.jobs.load_user__from_portal.read_items', return_value=[sample_email_item]):
            with patch('core.srv.jobs.load_user__from_portal.set_email_read', return_value=True):
                with patch('builtins.print'):  # Подавляем print

                    await run_load_user_from_portal()

                    mock_credentials.assert_called_once()
                    mock_account.assert_called_once()

# Импорт для PropertyMock
from unittest.mock import PropertyMock
