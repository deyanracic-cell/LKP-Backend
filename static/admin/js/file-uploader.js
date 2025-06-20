/**
 * Универсальный модуль для загрузки файлов
 */
class FileUploader {
    /**
     * Инициализация загрузчика файлов
     * @param {Object} options - Параметры настройки
     */
    constructor(options) {
        // Настройки по умолчанию
        this.settings = {
            selector: '.file-upload-container',
            acceptTypes: '*/*',
            uploadUrl: '/admin/upload_files/upload',
            entityId: '',
            entityType: '',
            parentFieldSelector: '', // Селектор поля для URL файла
            fileType: 'file',  // 'pdf', 'excel', 'image', 'file'
            maxFileSize: 10 * 1024 * 1024, // 10MB
            onFileSelected: null, // Функция обратного вызова при выборе файла
            onFileCleared: null,  // Функция обратного вызова при очистке
            onFileUploaded: null  // Функция обратного вызова после успешной загрузки
        };

        // Объединяем настройки по умолчанию с переданными
        Object.assign(this.settings, options);

        // Найдем DOM-элементы
        this.container = document.querySelector(this.settings.selector);
        if (!this.container) {
            console.error(`FileUploader: контейнер ${this.settings.selector} не найден`);
            return;
        }

        // Находим родительскую форму
        this.form = this.container.closest('form');
        if (!this.form) {
            console.error(`FileUploader: форма для контейнера ${this.settings.selector} не найдена`);
            return;
        }

        // Находим DOM-элементы в контейнере
        this.fileInput = this.container.querySelector('input[type="file"]');
        this.fileNameDisplay = this.container.querySelector('.file-name-display');
        this.selectButton = this.container.querySelector('.file-select-btn');
        this.clearButton = this.container.querySelector('.clear-form-btn');
        this.errorContainer = this.container.closest('.col-md-9')?.querySelector('.file-upload-component-error') || 
                              this.form.querySelector('.file-upload-component-error');
        
        // Находим поле для хранения URL файла по селектору
        this.parentField = null;
        if (this.settings.parentFieldSelector) {
            this.parentField = document.querySelector(this.settings.parentFieldSelector);
            if (!this.parentField) {
                console.warn(`FileUploader: поле ${this.settings.parentFieldSelector} не найдено`);
            }
        }

        // Выбранный файл хранится до отправки формы
        this.selectedFile = null;
        this.isUploading = false;

        // Создаем элемент прогресса загрузки
        this.progressBar = this.createProgressBar();

        // Инициализируем обработчики событий
        this.init();

        // Экспортируем публичные методы
        this.exportMethods();

        console.info(`FileUploader: компонент инициализирован (${this.settings.selector}, ${this.settings.entityType})`);
    }

    // Инициализация обработчиков событий
    init() {
        // Кнопка выбора файла
        if (this.selectButton) {
            this.selectButton.addEventListener('click', this.handleSelectButtonClick.bind(this));
        }

        // Изменение файла в input[type=file]
        if (this.fileInput) {
            // Устанавливаем допустимые типы файлов
            this.fileInput.accept = this.settings.acceptTypes;
            this.fileInput.addEventListener('change', this.handleFileChange.bind(this));
        }

        // Кнопка очистки
        if (this.clearButton) {
            this.clearButton.addEventListener('click', this.handleClear.bind(this));
        }

        // Обработка отправки формы
        if (this.form) {
            this.form.addEventListener('submit', this.handleFormSubmit.bind(this));
        }

        console.debug(`FileUploader: установлены обработчики событий для ${this.settings.selector}`);
    }

    // Экспортирует методы для внешнего использования
    exportMethods() {
        // Методы, которые должны быть доступны извне
        this.handleClear = this.handleClear.bind(this);
        this.hasSelectedFile = this.hasSelectedFile.bind(this);
        this.uploadSelectedFile = this.uploadSelectedFile.bind(this);
        this.setAcceptTypes = this.setAcceptTypes.bind(this);
        
        console.debug('FileUploader: публичные методы экспортированы');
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
     * Обработчик клика по кнопке выбора файла
     */
    handleSelectButtonClick() {
        console.debug('FileUploader: клик по кнопке выбора файла');
        // Запускаем клик по скрытому input[type=file]
        if (this.fileInput) {
            this.fileInput.click();
        }
    }

    /**
     * Обработчик изменения файла в input[type=file]
     */
    handleFileChange() {
        const file = this.fileInput?.files[0];
        
        if (!file) {
            console.debug('FileUploader: файл не выбран');
            return;
        }
        
        console.info(`FileUploader: выбран файл ${file.name} (${Math.round(file.size / 1024)} KB)`);
        
        // Проверка размера файла
        if (file.size > this.settings.maxFileSize) {
            const maxSizeMB = Math.round(this.settings.maxFileSize / 1024 / 1024);
            console.warn(`FileUploader: превышен максимальный размер файла (${maxSizeMB}MB)`);
            alert(`Размер файла превышает максимально допустимый (${maxSizeMB}МБ)`);
            this.fileInput.value = '';
            return;
        }

        // Проверка типа файла
        if (this.settings.acceptTypes !== '*/*') {
            const fileType = file.type;
            const fileName = file.name;
            const fileExt = fileName.split('.').pop().toLowerCase();
            
            // Проверка по MIME-типу или расширению
            let isValidType = false;
            
            if (this.settings.acceptTypes.includes(fileType)) {
                isValidType = true;
            } else if (this.settings.acceptTypes.includes(`.${fileExt}`)) {
                isValidType = true;
            } else if (this.settings.fileType === 'pdf' && (fileType === 'application/pdf' || fileExt === 'pdf')) {
                isValidType = true;
            } else if (this.settings.fileType === 'excel' && 
                      (fileType.includes('excel') || fileType.includes('spreadsheet') || 
                       fileExt === 'xlsx' || fileExt === 'xls')) {
                isValidType = true;
            } else if (this.settings.fileType === 'image' && 
                      (fileType.includes('image') || 
                       ['jpg', 'jpeg', 'png', 'gif'].includes(fileExt))) {
                isValidType = true;
            }
            
            if (!isValidType) {
                console.warn(`FileUploader: неверный тип файла ${fileType} (${fileExt})`);
                alert(`Неверный тип файла. Ожидается: ${this.settings.acceptTypes}`);
                this.fileInput.value = '';
                return;
            }
        }
        
        // Обновляем отображение имени файла
        if (this.fileNameDisplay) {
            this.fileNameDisplay.textContent = file.name;
        }
        
        // Сохраняем файл для последующей загрузки
        this.selectedFile = file;
        
        // Если есть callback при выборе файла, вызываем его
        if (typeof this.settings.onFileSelected === 'function') {
            this.settings.onFileSelected(file);
        }

        // Скрываем прогрессбар если он был показан ранее
        this.hideProgressBar();
        
        // Очищаем сообщение об ошибке
        this.showError('');
        
        console.debug(`FileUploader: файл ${file.name} сохранен для последующей загрузки`);
    }

    /**
     * Обработчик клика по кнопке очистки
     */
    handleClear() {
        console.debug('FileUploader: очистка формы загрузки');
        
        // Сбрасываем файловый input
        if (this.fileInput) {
            this.fileInput.value = '';
        }
        
        // Обновляем текст отображения имени файла
        if (this.fileNameDisplay) {
            this.fileNameDisplay.textContent = 'Файл не выбран';
        }
        
        // Сбрасываем выбранный файл
        this.selectedFile = null;
        
        // Скрываем прогресс-бар
        this.hideProgressBar();
        
        // Вызываем callback
        if (typeof this.settings.onFileCleared === 'function') {
            this.settings.onFileCleared();
        }
        
        // Очищаем сообщение об ошибке
        this.showError('');
        
        console.debug('FileUploader: компонент загрузки очищен');
    }

    /**
     * Обработчик отправки формы, перехватывает событие для загрузки файла
     * @param {Event} event - Событие отправки формы
     */
    handleFormSubmit(event) {
        // Если есть выбранный файл, но он еще не загружен
        if (this.selectedFile && !this.isUploading) {
            console.info('FileUploader: перехват отправки формы для загрузки файла');
            
            // Отменяем стандартное поведение отправки формы
            event.preventDefault();
            
            // Отмечаем, что загрузка началась
            this.isUploading = true;
            
            // Загружаем файл и после успешной загрузки отправляем форму
            this.uploadSelectedFile(() => {
                console.info('FileUploader: файл успешно загружен, продолжаем отправку формы');
                
                // Небольшая задержка перед отправкой формы
                setTimeout(() => {
                    this.isUploading = false;
                    this.form.submit();
                }, 100);
            });
            
            return false;
        }
    }

    /**
     * Загружает выбранный файл на сервер
     * @param {Function} callback - Функция, которая будет вызвана после успешной загрузки
     */
    uploadSelectedFile(callback) {
        if (!this.selectedFile) {
            console.warn('FileUploader: попытка загрузить файл, но файл не выбран');
            if (typeof callback === 'function') callback();
            return;
        }
        
        console.info(`FileUploader: начинаем загрузку файла ${this.selectedFile.name}`);
        
        // Показываем индикатор прогресса
        this.showProgressBar();
        
        // Отключаем кнопки на время загрузки
        this.toggleButtons(false);
        
        // Подготавливаем данные для отправки
        const formData = new FormData();
        formData.append('file', this.selectedFile);
        
        // Добавляем информацию о сущности, если указана
        if (this.settings.entityType) {
            formData.append('entity_type', this.settings.entityType);
            console.debug(`FileUploader: установлен entity_type=${this.settings.entityType}`);
        }
        
        if (this.settings.entityId) {
            formData.append('entity_id', this.settings.entityId);
            console.debug(`FileUploader: установлен entity_id=${this.settings.entityId}`);
        }
        
        // Выполняем AJAX-запрос для загрузки файла
        const xhr = new XMLHttpRequest();
        xhr.open('POST', this.settings.uploadUrl, true);
        
        // Обработчик прогресса загрузки
        xhr.upload.onprogress = (e) => {
            if (e.lengthComputable) {
                const percentComplete = Math.round((e.loaded / e.total) * 100);
                this.updateProgressBar(percentComplete);
            }
        };
        
        // Обработчик успешного завершения запроса
        xhr.onload = () => {
            // Включаем кнопки обратно
            this.toggleButtons(true);
            console.debug(`FileUploader: получен ответ от сервера, статус ${xhr.status}`);
            
            if (xhr.status === 200) {
                try {
                    const data = JSON.parse(xhr.responseText);
                    
                    if (data.status === 'success' && data.url) {
                        console.info(`FileUploader: файл успешно загружен, URL=${data.url}`);
                        
                        // Обновляем значение родительского поля с URL файла
                        if (this.parentField) {
                            this.parentField.value = data.url;
                            console.debug(`FileUploader: обновлено значение поля ${this.settings.parentFieldSelector}`);
                        }
                        
                        // Вызываем callback при успешной загрузке
                        if (typeof this.settings.onFileUploaded === 'function') {
                            this.settings.onFileUploaded(this.selectedFile, data);
                        }
                        
                        // Вызываем callback завершения операции
                        if (typeof callback === 'function') {
                            callback(data);
                        }
                    } else {
                        // В случае ошибки в ответе сервера
                        this.showError(data.message || 'Ошибка загрузки файла');
                        console.error(`FileUploader: ошибка в ответе сервера - ${data.message || 'Неизвестная ошибка'}`);
                    }
                } catch (e) {
                    this.showError('Ошибка обработки ответа сервера');
                    console.error(`FileUploader: ошибка обработки ответа - ${e.message}`);
                }
            } else {
                // В случае ошибки HTTP
                this.showError(`Ошибка загрузки (${xhr.status})`);
                console.error(`FileUploader: ошибка HTTP ${xhr.status} - ${xhr.responseText}`);
            }
            
            // В любом случае скрываем прогресс-бар
            this.hideProgressBar();
        };
        
        // Обработчик ошибки
        xhr.onerror = () => {
            this.toggleButtons(true);
            this.hideProgressBar();
            this.showError('Ошибка соединения с сервером');
            console.error('FileUploader: ошибка соединения с сервером');
        };
        
        // Отправляем запрос
        xhr.send(formData);
    }

    /**
     * Отображает/скрывает индикатор прогресса
     */
    showProgressBar() {
        if (this.progressBar) {
            this.progressBar.classList.remove('d-none');
            const bar = this.progressBar.querySelector('.progress-bar');
            if (bar) {
                bar.style.width = '0%';
                bar.textContent = '0%';
            }
        }
    }

    /**
     * Скрывает индикатор прогресса
     */
    hideProgressBar() {
        if (this.progressBar) {
            this.progressBar.classList.add('d-none');
        }
    }

    /**
     * Обновляет состояние индикатора прогресса
     * @param {number} percent - Процент завершения (0-100)
     */
    updateProgressBar(percent) {
        if (this.progressBar) {
            const bar = this.progressBar.querySelector('.progress-bar');
            if (bar) {
                bar.style.width = percent + '%';
                bar.textContent = percent + '%';
            }
        }
    }

    /**
     * Включает/отключает кнопки загрузчика
     * @param {boolean} enable - true для включения, false для отключения
     */
    toggleButtons(enable) {
        if (this.selectButton) {
            this.selectButton.disabled = !enable;
        }
        
        if (this.clearButton) {
            this.clearButton.disabled = !enable;
        }
    }

    /**
     * Отображает сообщение об ошибке
     * @param {string} message - Текст ошибки
     */
    showError(message) {
        if (this.errorContainer) {
            this.errorContainer.textContent = message;
            this.errorContainer.style.display = message ? 'block' : 'none';
        }
    }

    /**
     * Проверяет, выбран ли файл
     * @returns {boolean} true если файл выбран
     */
    hasSelectedFile() {
        return this.selectedFile !== null;
    }
    
    /**
     * Изменяет допустимые типы файлов
     * @param {string} acceptTypes - Строка с допустимыми типами файлов
     */
    setAcceptTypes(acceptTypes) {
        console.debug(`FileUploader: изменение допустимых типов файлов на ${acceptTypes}`);
        this.settings.acceptTypes = acceptTypes;
        
        if (this.fileInput) {
            this.fileInput.accept = acceptTypes;
        }
    }
}

/**
 * Глобальный объект для логирования
 */
const logger = {
    debug: function(message) {
        console.debug(`[DEBUG] ${message}`);
    },
    info: function(message) {
        console.info(`[INFO] ${message}`);
    },
    success: function(message) {
        console.log(`[SUCCESS] ${message}`);
    },
    warning: function(message) {
        console.warn(`[WARNING] ${message}`);
    },
    error: function(message) {
        console.error(`[ERROR] ${message}`);
    }
};