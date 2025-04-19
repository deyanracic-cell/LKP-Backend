/**
 * Универсальный модуль для загрузки файлов
 */
class FileUploader {
    /**
     * Инициализация загрузчика файлов
     * @param {Object} options - Параметры настройки
     */
    constructor(options) {
        this.settings = {
            selector: '.file-upload-container',
            acceptTypes: '*/*',
            uploadUrl: '/admin/upload_files/upload',
            entityId: '',
            entityType: '',
            variableName: '',
            fileType: 'file',
            parentFieldId: '',
            maxFileSize: 10 * 1024 * 1024 // 10MB
        };

        // Объединяем настройки по умолчанию с переданными
        Object.assign(this.settings, options);

        // Находим DOM-элементы
        this.container = document.querySelector(this.settings.selector);
        if (!this.container) return;

        this.form = this.container.closest('form') || this.container.querySelector('form');
        this.fileInput = this.container.querySelector('input[type="file"]');
        this.fileNameDisplay = this.container.querySelector('.file-name-display');
        this.selectButton = this.container.querySelector('.file-select-btn');
        this.clearButton = this.container.querySelector('.clear-form-btn');

        // Выбранный файл хранится до отправки формы
        this.selectedFile = null;

        // Привязываем методы к контексту класса
        this.handleFileSelect = this.handleFileSelect.bind(this);
        this.handleClearForm = this.handleClearForm.bind(this);
        this.handleFormSubmit = this.handleFormSubmit.bind(this);
        this.uploadFile = this.uploadFile.bind(this);

        // Создаем элемент прогресса
        this.progressBar = this.createProgressBar();

        // Инициализируем обработчики событий
        this.init();

        console.log('FileUploader инициализирован:', this.settings);
    }

    /**
     * Инициализация обработчиков событий
     */
    init() {
        if (this.selectButton) {
            this.selectButton.addEventListener('click', () => {
                console.log('Клик по кнопке выбора файла');
                this.fileInput.click();
            });
        }

        if (this.fileInput) {
            this.fileInput.addEventListener('change', this.handleFileSelect);
        }

        if (this.clearButton) {
            this.clearButton.addEventListener('click', this.handleClearForm);
        }

        // Настройка перехвата события отправки формы
        this.setupFormSubmit();

        console.log('Инициализированы обработчики событий для загрузчика файлов');
    }

    /**
     * Настройка перехвата отправки формы
     */
    setupFormSubmit() {
        // Для iframe пытаемся получить родительскую форму
        if (window.top !== window) {
            try {
                const parentWindow = window.top;
                const parentForm = parentWindow.document.querySelector('form');
                
                if (parentForm) {
                    console.log('Настройка обработчика отправки для родительской формы');
                    parentForm.addEventListener('submit', this.handleFormSubmit);
                } else {
                    console.warn('Родительская форма не найдена');
                }
            } catch (error) {
                console.error('Ошибка при настройке перехвата формы:', error);
            }
        } else {
            // Для основного окна
            console.log('Настройка обработчика для основного окна');
        }
    }

    /**
     * Создание элемента индикатора прогресса
     * @returns {HTMLElement} Элемент прогрессбара
     */
    createProgressBar() {
        const progressBar = document.createElement('div');
        progressBar.className = 'progress mt-2 d-none';
        progressBar.innerHTML = `<div class="progress-bar" role="progressbar" style="width: 0%" aria-valuenow="0" aria-valuemin="0" aria-valuemax="100">0%</div>`;
        
        if (this.container) {
            const inputGroup = this.container.querySelector('.input-group');
            if (inputGroup) {
                inputGroup.insertAdjacentElement('afterend', progressBar);
            }
        }
        
        return progressBar;
    }

    /**
     * Обработчик выбора файла
     * @param {Event} event - Событие выбора файла
     */
    handleFileSelect(event) {
        console.log('Выбран файл');
        const file = this.fileInput.files[0];
        
        if (!file) return;
        
        // Проверка размера файла
        if (file.size > this.settings.maxFileSize) {
            alert(`Размер файла превышает максимально допустимый (${Math.round(this.settings.maxFileSize / 1024 / 1024)}МБ)`);
            this.fileInput.value = '';
            return;
        }
        
        // Обновляем отображение имени файла
        if (this.fileNameDisplay) {
            this.fileNameDisplay.textContent = file.name;
        }
        
        // Обновляем информацию о выбранном файле в родительском окне
        this.updateFileInfoInParent(file.name);
        
        // Сохраняем файл для последующей загрузки
        this.selectedFile = file;
        
        // Сбрасываем скрытое поле в родительском окне
        this.resetParentFieldValue();
        
        // Скрываем прогрессбар если он был показан ранее
        this.hideProgressBar();
        
        console.log('Файл сохранен для последующей загрузки:', file.name);
    }

    /**
     * Обработчик очистки формы
     */
    handleClearForm() {
        console.log('Очистка формы');
        
        // Сбрасываем значение поля выбора файла
        if (this.fileInput) {
            this.fileInput.value = '';
        }
        
        // Очищаем текст имени файла
        if (this.fileNameDisplay) {
            this.fileNameDisplay.textContent = 'Выберите файл';
        }
        
        // Сбрасываем сохраненный файл
        this.selectedFile = null;
        
        // Очищаем данные в родительском окне
        this.updateFileInfoInParent(null);
        this.resetParentFieldValue();
        
        // Скрываем прогрессбар
        this.hideProgressBar();
        
        console.log('Форма очищена');
    }

    /**
     * Обработчик отправки формы
     * @param {Event} event - Событие отправки формы
     */
    handleFormSubmit(event) {
        if (this.selectedFile) {
            console.log('Перехват отправки формы для загрузки файла');
            event.preventDefault();
            
            // Сохраняем ссылку на форму
            const form = event.target;
            
            // Загружаем файл и после успеха отправляем форму
            this.uploadFile(this.selectedFile, () => {
                console.log('Загрузка завершена, отправляем форму');
                setTimeout(() => form.submit(), 100);
            });
            
            return false;
        }
    }

    /**
     * Обновляет информацию о файле в родительском окне
     * @param {string|null} fileName - Имя файла или null для очистки
     */
    updateFileInfoInParent(fileName) {
        try {
            const parentWindow = window.top || window;
            
            // Ищем элементы в родительском окне для обновления
            const fileNameElements = [
                parentWindow.document.querySelector('.instruction_filename'),
                parentWindow.document.querySelector('.document_filename'),
                parentWindow.document.querySelector('.file_template_filename')
            ].filter(Boolean);
            
            if (fileNameElements.length > 0) {
                fileNameElements.forEach(element => {
                    if (fileName) {
                        element.textContent = 'Выбран файл: ' + fileName;
                        element.classList.remove('text-muted');
                        element.classList.add('text-primary');
                    } else {
                        element.textContent = 'Файл не выбран';
                        element.classList.remove('text-primary');
                        element.classList.add('text-muted');
                    }
                });
                console.log('Обновлена информация о файле в родительском окне');
            } else {
                console.log('Не найдены элементы для отображения информации о файле в родительском окне');
            }
        } catch (error) {
            console.error('Ошибка при обновлении информации в родительском окне:', error);
        }
    }

    /**
     * Сбрасывает значение поля в родительском окне
     */
    resetParentFieldValue() {
        try {
            if (this.settings.parentFieldId) {
                const parentWindow = window.top || window;
                const parentField = parentWindow.document.querySelector(`#${this.settings.parentFieldId}`);
                
                if (parentField) {
                    parentField.value = '';
                    console.log(`Сброшено значение поля #${this.settings.parentFieldId} в родительском окне`);
                }
            }
        } catch (error) {
            console.error('Ошибка при сбросе значения поля в родительском окне:', error);
        }
    }

    /**
     * Показывает индикатор прогресса
     */
    showProgressBar() {
        if (this.progressBar) {
            this.progressBar.classList.remove('d-none');
            console.log('Показан индикатор прогресса');
        }
    }

    /**
     * Скрывает индикатор прогресса
     */
    hideProgressBar() {
        if (this.progressBar) {
            this.progressBar.classList.add('d-none');
            const bar = this.progressBar.querySelector('.progress-bar');
            if (bar) {
                bar.style.width = '0%';
                bar.textContent = '0%';
            }
            console.log('Скрыт индикатор прогресса');
        }
    }

    /**
     * Обновляет индикатор прогресса
     * @param {number} percent - Процент завершения (0-100)
     */
    updateProgressBar(percent) {
        if (this.progressBar) {
            const bar = this.progressBar.querySelector('.progress-bar');
            if (bar) {
                bar.style.width = percent + '%';
                bar.textContent = percent + '%';
                console.log('Прогресс загрузки:', percent + '%');
            }
        }
    }

    /**
     * Загрузка файла на сервер
     * @param {File} file - Файл для загрузки
     * @param {Function} callback - Функция обратного вызова после успешной загрузки
     */
    uploadFile(file, callback) {
        console.log('Начало загрузки файла:', file.name);
        
        // Подготовка данных для отправки
        const formData = new FormData();
        formData.append('file', file);
        
        // Добавляем необходимые данные в FormData
        if (this.settings.entityId) {
            formData.append('entity_id', this.settings.entityId);
            console.log('Добавлен entity_id:', this.settings.entityId);
        }
        
        if (this.settings.entityType) {
            formData.append('entity_type', this.settings.entityType);
            console.log('Добавлен entity_type:', this.settings.entityType);
        }
        
        if (this.settings.variableName) {
            formData.append('variable_name', this.settings.variableName);
            console.log('Добавлен variable_name:', this.settings.variableName);
        }

        // Показываем индикатор прогресса
        this.showProgressBar();
        
        // Создаем и настраиваем объект для запроса
        const xhr = new XMLHttpRequest();
        xhr.open('POST', this.settings.uploadUrl, true);
        
        // Обработчик прогресса загрузки
        xhr.upload.onprogress = (e) => {
            if (e.lengthComputable) {
                const percentComplete = Math.round((e.loaded / e.total) * 100);
                this.updateProgressBar(percentComplete);
            }
        };
        
        // Обработчик завершения запроса
        xhr.onload = () => {
            console.log('Получен ответ от сервера, статус:', xhr.status);
            
            if (xhr.status === 200) {
                try {
                    const data = JSON.parse(xhr.responseText);
                    console.log('Данные ответа:', data);
                    
                    // Обрабатываем успешный ответ
                    this.handleSuccessResponse(data);
                    
                    // Вызываем callback, если он предоставлен
                    if (typeof callback === 'function') {
                        callback(data);
                    }
                } catch (error) {
                    console.error('Ошибка обработки ответа:', error);
                    alert('Ошибка обработки ответа сервера');
                }
            } else if (xhr.status === 413) {
                console.error('Ошибка: Слишком большой файл');
                alert('Слишком большой файл!');
            } else {
                console.error('Ошибка загрузки, ответ:', xhr.responseText);
                alert('Ошибка при загрузке файла. Код: ' + xhr.status);
            }
            
            // Скрываем индикатор прогресса
            this.hideProgressBar();
        };
        
        // Обработчик ошибки
        xhr.onerror = (error) => {
            console.error('Ошибка соединения:', error);
            alert('Ошибка соединения с сервером');
            this.hideProgressBar();
        };
        
        // Отправляем запрос
        xhr.send(formData);
        console.log('Отправлен запрос на загрузку файла');
    }

    /**
     * Обработка успешного ответа от сервера
     * @param {Object} data - Данные ответа
     */
    handleSuccessResponse(data) {
        console.log('Обработка успешного ответа:', data);
        
        const fileUrl = data.url || data.path || '';
        if (!fileUrl) {
            console.warn('В ответе нет URL файла');
            return;
        }
        
        try {
            const parentWindow = window.top || window;
            
            // Определяем тип файла для соответствующей обработки
            switch (this.settings.fileType) {
                case 'pdf':
                    this.handlePdfResponse(parentWindow, fileUrl);
                    break;
                
                case 'excel':
                    this.handleExcelResponse(parentWindow, fileUrl);
                    break;
                
                case 'image':
                    this.handleImageResponse(parentWindow, fileUrl);
                    break;
                
                default:
                    this.handleGenericFileResponse(parentWindow, fileUrl);
            }
            
            console.log('Успешно обработан ответ для типа файла:', this.settings.fileType);
        } catch (error) {
            console.error('Ошибка при обработке успешного ответа:', error);
        }
    }

    /**
     * Обработка ответа для PDF файла
     * @param {Window} parentWindow - Родительское окно
     * @param {string} fileUrl - URL файла
     */
    handlePdfResponse(parentWindow, fileUrl) {
        const variableName = this.settings.variableName;
        
        // Обновляем скрытое поле с URL файла
        const inputElem = parentWindow.document.querySelector(`[name="${variableName}"]`);
        if (inputElem) {
            inputElem.value = fileUrl;
            console.log(`Установлен URL PDF файла в поле [name="${variableName}"]`);
        }
        
        // Вызываем функцию загрузки в родительском окне
        if (typeof parentWindow.loadInstruction === 'function') {
            parentWindow.loadInstruction(fileUrl);
            console.log('Вызвана функция loadInstruction в родительском окне');
        } else if (typeof parentWindow.loadFileTemplate === 'function') {
            parentWindow.loadFileTemplate(fileUrl);
            console.log('Вызвана функция loadFileTemplate в родительском окне');
        } else {
            console.warn('В родительском окне нет подходящей функции для обработки PDF');
        }
    }

    /**
     * Обработка ответа для Excel файла
     * @param {Window} parentWindow - Родительское окно
     * @param {string} fileUrl - URL файла
     */
    handleExcelResponse(parentWindow, fileUrl) {
        const parentFieldId = this.settings.parentFieldId;
        
        // Обновляем поле с URL файла
        const fileIdInput = parentWindow.document.querySelector(`#${parentFieldId}`);
        if (fileIdInput) {
            fileIdInput.value = fileUrl;
            console.log(`Установлен URL Excel файла в поле #${parentFieldId}`);
        }
        
        // Вызываем функцию загрузки инструкции, если доступна
        if (typeof parentWindow.loadInstruction === 'function') {
            parentWindow.loadInstruction(fileUrl);
            console.log('Вызвана функция loadInstruction в родительском окне');
        }
    }

    /**
     * Обработка ответа для изображения
     * @param {Window} parentWindow - Родительское окно
     * @param {string} fileUrl - URL файла
     */
    handleImageResponse(parentWindow, fileUrl) {
        const variableName = this.settings.variableName;
        
        // Обновляем скрытое поле, ссылку и изображение
        const inputElem = parentWindow.document.querySelector(`[name="${variableName}"]`);
        const linkElem = parentWindow.document.querySelector(`.${variableName}_a`);
        const imgElem = parentWindow.document.querySelector(`.${variableName}_img`);
        
        if (inputElem) {
            inputElem.value = fileUrl;
            console.log(`Установлен URL изображения в поле [name="${variableName}"]`);
        }
        
        if (linkElem) {
            linkElem.href = fileUrl;
            console.log(`Обновлена ссылка .${variableName}_a`);
        }
        
        if (imgElem) {
            imgElem.src = fileUrl;
            console.log(`Обновлено изображение .${variableName}_img`);
        }
    }

    /**
     * Обработка ответа для общего файла
     * @param {Window} parentWindow - Родительское окно
     * @param {string} fileUrl - URL файла
     */
    handleGenericFileResponse(parentWindow, fileUrl) {
        // Сначала пробуем использовать loadDocument если доступно
        if (typeof parentWindow.loadDocument === 'function') {
            parentWindow.loadDocument(fileUrl);
            console.log('Вызвана функция loadDocument в родительском окне');
            return;
        }
        
        // Если нет специальной функции, обновляем поле файла и текстовую информацию
        const documentFileInput = parentWindow.document.querySelector('#document_file');
        if (documentFileInput) {
            documentFileInput.value = fileUrl;
            console.log('Установлен URL файла в поле #document_file');
        }
        
        // Обновляем отображение имени файла
        const filenameElem = parentWindow.document.querySelector('.document_filename');
        if (filenameElem) {
            const filename = fileUrl.split('/').pop();
            filenameElem.textContent = 'Файл: ' + filename;
            filenameElem.classList.remove('text-muted');
            filenameElem.classList.add('text-primary');
            filenameElem.href = fileUrl;
            console.log('Обновлена информация о файле в .document_filename');
        }
    }

    /**
     * Проверяет наличие выбранного файла
     * @returns {boolean} true если есть выбранный файл
     */
    hasSelectedFile() {
        return this.selectedFile !== null;
    }
}

// Экспортируем функцию для инициализации в глобальный контекст
function initFileUploader(options) {
    return new FileUploader(options);
} 