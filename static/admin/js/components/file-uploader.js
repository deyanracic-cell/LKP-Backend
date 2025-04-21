/**
 * Универсальный компонент для загрузки файлов
 * @param {Object} options - параметры настройки загрузчика
 * @param {string} options.selector - селектор контейнера для загрузчика
 * @param {string} options.acceptTypes - типы принимаемых файлов
 * @param {string} options.uploadUrl - URL для загрузки файла
 * @param {string} options.fileIdField - имя поля для хранения ID файла
 * @param {string} options.variableName - имя переменной для хранения пути к файлу
 * @param {boolean} options.autoUpload - автоматическая загрузка при выборе файла
 * @param {string} options.buttonClass - класс кнопки для ручной загрузки
 * @param {string} options.fileType - тип файла ('excel', 'pdf', 'image')
 * @param {Function} options.onSuccess - колбэк при успешной загрузке
 */
function initFileUploader(options) {
    // Слияние настроек по умолчанию и переданных пользователем
    const settings = Object.assign({
        selector: '.file-upload-container',
        acceptTypes: '*/*',
        uploadUrl: '/admin/upload_files/upload',
        fileIdField: '',
        variableName: '',
        autoUpload: false,
        buttonClass: '.save_file_button',
        fileType: 'file',
        onSuccess: null,
        showProgress: true,
        maxFileSize: 10 * 1024 * 1024, // 10MB
    }, options);
    
    // DOM-элементы
    const container = document.querySelector(settings.selector);
    if (!container) return;
    
    const fileInput = container.querySelector('input[type="file"]');
    const fileNameDisplay = container.querySelector('.file-name-display');
    const selectButton = container.querySelector('.file-select-btn');
    const clearButton = container.querySelector('.clear-form-btn');

    console.log("Начали загрузку файла...")

    // Создаем элемент прогресса, если нужно показывать прогресс
    let progressBar = null;
    if (settings.showProgress) {
        progressBar = document.createElement('div');
        progressBar.className = 'progress mt-2 d-none';
        progressBar.innerHTML = `<div class="progress-bar" role="progressbar" style="width: 0%" aria-valuenow="0" aria-valuemin="0" aria-valuemax="100">0%</div>`;
        container.querySelector('.input-group').insertAdjacentElement('afterend', progressBar);
    }
    
    // Хранилище для выбранного файла
    let selectedFile = null;
    
    // Обработчики событий
    
    // Клик по кнопке выбора файла
    selectButton.addEventListener('click', () => {
        console.log("Клик по кнопке выбора файла")
        fileInput.click();
    });
    
    // Изменение файла
    fileInput.addEventListener('change', () => {
        console.log("Изменение файла")

        const file = fileInput.files[0];
        if (!file) return;
        
        // Проверка размера файла
        if (file.size > settings.maxFileSize) {
            alert(`Размер файла превышает максимально допустимый (${Math.round(settings.maxFileSize / 1024 / 1024)}МБ)`);
            fileInput.value = '';
            return;
        }
        // Обновляем отображение имени файла
        if (fileNameDisplay) {
            fileNameDisplay.textContent = file.name;
        }
        
        // Обновляем информацию о выбранном файле в родительском окне
        updateParentWindow(file.name);
        
        // Сохраняем файл для последующей загрузки
        selectedFile = file;
        
        // Сбрасываем значение скрытого поля
        resetFileIdField();

        // Если есть прогресс-бар, скрываем его
        if (progressBar) {
            progressBar.classList.add('d-none');
            const bar = progressBar.querySelector('.progress-bar');
            bar.style.width = '0%';
            bar.textContent = '0%';
        }
        
        // Автоматическая загрузка, если включена
        if (settings.autoUpload) {
            uploadFile(file);
        }
    });
    
    // Обработчик очистки формы
    clearButton.addEventListener('click', () => {
        // Сбрасываем форму
        if (container.querySelector('form')) {
            container.querySelector('form').reset();
        } else {
            fileInput.value = '';
        }
        
        // Очищаем отображение имени файла
        if (fileNameDisplay) {
            fileNameDisplay.textContent = 'Выберите файл';
        }
        
        // Очищаем информацию о файле в родительском окне
        updateParentWindow(null);
        
        // Сбрасываем данные
        selectedFile = null;
        
        // Очищаем поля в родительском окне
        resetFileIdField();
        
        // Если есть прогресс-бар, скрываем его
        if (progressBar) {
            progressBar.classList.add('d-none');
            const bar = progressBar.querySelector('.progress-bar');
            bar.style.width = '0%';
            bar.textContent = '0%';
        }
        
        // Для изображений очищаем превью
        if (settings.fileType === 'image' && settings.variableName) {
            clearImagePreview();
        }
    });

    // Ручная загрузка по кнопке
    if (!settings.autoUpload && settings.buttonClass) {
        console.log("Настройка обработчика для кнопки:", settings.buttonClass);
        
        // Для iframe обрабатываем событие submit в родительском окне
        if (window.top !== window) {
            const parentWindow = window.top;
            if (parentWindow) {
                try {
                    // Находим форму родительского окна (содержащую iframe)
                    const parentForm = parentWindow.document.querySelector('form');
                    if (parentForm) {
                        // Перехватываем событие отправки родительской формы
                        parentForm.addEventListener('submit', function(e) {
                            if (selectedFile) {
                                // Если есть выбранный файл, отменяем отправку формы
                                e.preventDefault();
                                
                                // Флаг для отслеживания завершения загрузки
                                let uploadComplete = false;
                                
                                // Сохраняем ссылку на форму
                                const form = this;
                                
                                // Устанавливаем обработчик для отслеживания успешной загрузки
                                const originalSuccessHandler = handleSuccessResponse;
                                handleSuccessResponse = function(data) {
                                    // Вызываем оригинальный обработчик
                                    originalSuccessHandler(data);
                                    
                                    // Восстанавливаем обработчик
                                    handleSuccessResponse = originalSuccessHandler;
                                    
                                    // Отмечаем, что загрузка завершена успешно
                                    uploadComplete = true;
                                    
                                    // После успешной загрузки отправляем форму
                                    console.log("Файл успешно загружен, отправляем форму");
                                    setTimeout(function() {
                                        form.submit();
                                    }, 100);
                                };
                                
                                // Запускаем загрузку
                                console.log("Загружаем файл перед отправкой формы");
                                uploadFile(selectedFile);
                                
                                return false;
                            }
                        });
                    }
                } catch (err) {
                    console.error("Ошибка при настройке обработчиков событий в родительском окне:", err);
                }
            }
        } else {
            // Для основного окна (не iframe)
            document.addEventListener('click', (e) => {
                const saveButton = e.target.closest(settings.buttonClass);
                if (saveButton) {
                    console.log("Клик по кнопке Save в основном окне");
                    handleSaveButtonClick();
                }
            });
        }
    }
    
    // Функция загрузки файла
    function uploadFile(file) {
        console.log("=== Начало загрузки файла");
        console.log("Тип файла:", settings.fileType);
        console.log("URL загрузки:", settings.uploadUrl);
        console.log("fileIdField:", settings.fileIdField);
        console.log("variableName:", settings.variableName);

        // Подготовка данных для отправки
        const formData = new FormData();
        formData.append('file', file);
        
        // Определяем ID инструкции
        let instruction_id = '';
        let document_id = '';
        let entity_id = '';
        let entity_type = '';
        
        // Проверяем URL загрузки для определения типа ID
        const isDocumentUpload = settings.uploadUrl.includes('upload_document');
        const isRegistrationUpload = settings.uploadUrl.includes('registration/upload_file');
        
        // Получаем ID из variableName
        if (settings.variableName) {
            if (isDocumentUpload) {
                // Для документов не фильтруем специальные значения
                document_id = settings.variableName;
                console.log(`ID документа из variableName: "${document_id}"`);
            } else if (isRegistrationUpload) {
                // Для файлов регистрации используем entity_id и entity_type
                entity_id = settings.entityId || '';
                entity_type = settings.entityType || 'commercial_offer';
                console.log(`ID сущности из variableName: "${entity_id}", тип: "${entity_type}"`);
            } else if (settings.variableName !== 'instruction' && settings.variableName !== 'undefined') {
                // Для инструкций фильтруем значения "instruction" и "undefined"
                instruction_id = settings.variableName;
                console.log(`ID инструкции из variableName: "${instruction_id}"`);
            }
        }
        // Для Excel используем fileIdField
        else if (settings.fileIdField) {
            if (isDocumentUpload) {
                // Для документов не фильтруем специальные значения
                document_id = settings.fileIdField;
                console.log(`ID документа из fileIdField: "${document_id}"`);
            } else if (isRegistrationUpload) {
                // Для файлов регистрации используем entity_id и entity_type
                entity_id = settings.entityId || settings.fileIdField;
                entity_type = settings.entityType || 'commercial_offer';
                console.log(`ID сущности из fileIdField: "${entity_id}", тип: "${entity_type}"`);
            } else if (settings.fileIdField !== 'instruction' && settings.fileIdField !== 'undefined') {
                // Для инструкций фильтруем значения "instruction" и "undefined"
                instruction_id = settings.fileIdField;
                console.log(`ID инструкции из fileIdField: "${instruction_id}"`);
            }
        }
        
        // Если ID по-прежнему не определен, пытаемся получить его из URL
        if ((!instruction_id && !isDocumentUpload && !isRegistrationUpload) || 
            (!document_id && isDocumentUpload) || 
            (!entity_id && isRegistrationUpload)) {
            try {
                // Получаем ID из URL параметра
                const urlParams = new URLSearchParams(window.location.search);
                const idFromUrl = urlParams.get('id');
                if (idFromUrl) {
                    if (isDocumentUpload) {
                        document_id = idFromUrl;
                        console.log(`ID документа получен из URL параметра: "${document_id}"`);
                    } else if (isRegistrationUpload) {
                        entity_id = idFromUrl;
                        console.log(`ID сущности получен из URL параметра: "${entity_id}"`);
                    } else {
                        instruction_id = idFromUrl;
                        console.log(`ID инструкции получен из URL параметра: "${instruction_id}"`);
                    }
                }
                // Пытаемся получить из родительского окна
                else {
                    const parentWindow = window.top || window;
                    const parentUrlParams = new URLSearchParams(parentWindow.location.search);
                    const parentIdFromUrl = parentUrlParams.get('id');
                    
                    if (parentIdFromUrl) {
                        if (isDocumentUpload) {
                            document_id = parentIdFromUrl;
                            console.log(`ID документа получен из URL параметра родителя: "${document_id}"`);
                        } else if (isRegistrationUpload) {
                            entity_id = parentIdFromUrl;
                            console.log(`ID сущности получен из URL параметра родителя: "${entity_id}"`);
                        } else {
                            instruction_id = parentIdFromUrl;
                            console.log(`ID инструкции получен из URL параметра родителя: "${instruction_id}"`);
                        }
                    }
                    // Пытаемся извлечь из пути
                    else {
                        const path = parentWindow.location.pathname;
                        const pathParts = path.split('/');
                        const potentialId = pathParts[pathParts.length - 1];
                        
                        if (potentialId && potentialId !== 'new') {
                            if (isDocumentUpload || path.includes('/documents/')) {
                                document_id = potentialId;
                                console.log(`ID документа получен из пути: "${document_id}"`);
                            } else if (isRegistrationUpload || path.includes('/registration/')) {
                                entity_id = potentialId;
                                entity_type = 'commercial_offer';
                                console.log(`ID сущности получен из пути: "${entity_id}", тип: "${entity_type}"`);
                            } else if (path.includes('/instructions/')) {
                                instruction_id = potentialId;
                                console.log(`ID инструкции получен из пути: "${instruction_id}"`);
                            }
                        }
                    }
                }
            } catch (e) {
                console.error("Ошибка при получении ID из URL:", e);
            }
        }
        
        // Добавляем ID в FormData в зависимости от типа загрузки
        if (isDocumentUpload) {
            // Для документов не проверяем на ключевые слова
            if (document_id) {
                formData.append('document_id', document_id);
                console.log(`Добавлен document_id в FormData: "${document_id}"`);
            } else {
                console.warn("ID документа не определен:", document_id);
            }
        } else if (isRegistrationUpload) {
            // Для файлов регистрации
            if (entity_id) {
                formData.append('entity_id', entity_id);
                console.log(`Добавлен entity_id в FormData: "${entity_id}"`);
            }
            if (entity_type) {
                formData.append('file_type', entity_type);
                console.log(`Добавлен file_type в FormData: "${entity_type}"`);
            }
        } else {
            if (instruction_id && instruction_id !== 'instruction' && instruction_id !== 'undefined' && instruction_id !== 'new') {
                formData.append('instruction_id', instruction_id);
                console.log(`Добавлен instruction_id в FormData: "${instruction_id}"`);
            } else {
                console.warn("ID инструкции не определен или некорректен:", instruction_id);
            }
        }
        
        // Если есть прогресс-бар, показываем его
        if (progressBar) {
            progressBar.classList.remove('d-none');
        }
        
        // Отключаем кнопки на время загрузки
        toggleButtons(false);
        
        // Fetch запрос для загрузки файла
        const xhr = new XMLHttpRequest();
        xhr.open('POST', settings.uploadUrl, true);
        
        xhr.upload.onprogress = (e) => {
            if (e.lengthComputable && progressBar) {
                const percentComplete = Math.round((e.loaded / e.total) * 100);
                const bar = progressBar.querySelector('.progress-bar');
                bar.style.width = percentComplete + '%';
                bar.textContent = percentComplete + '%';
                console.log("Прогресс загрузки:", percentComplete + "%");
            }
        };
        
        xhr.onload = function() {
            // Включаем кнопки обратно
            toggleButtons(true);
            console.log("Ответ сервера, статус:", xhr.status);
            
            if (xhr.status === 200) {
                try {
                    const data = JSON.parse(xhr.responseText);
                    console.log("Данные ответа:", data);
                    handleSuccessResponse(data);
                } catch (e) {
                    console.error("Ошибка обработки ответа:", e);
                    showError('Ошибка обработки ответа сервера');
                }
            } else if (xhr.status === 413) {
                showError('Слишком большой файл!');
            } else {
                console.error("Ошибка загрузки, ответ:", xhr.responseText);
                showError('Ошибка при загрузке файла. Код: ' + xhr.status);
            }
        };
        
        xhr.onerror = function(e) {
            toggleButtons(true);
            console.error("Ошибка соединения:", e);
            showError('Ошибка соединения с сервером');
        };
        
        for (const [key, value] of formData.entries()) {
            console.log(`Отправляемые данные: ${key} = ${value}`);
        }
        xhr.send(formData);
    }
    
    // Включение/отключение кнопок
    function toggleButtons(enable) {
        selectButton.disabled = !enable;
        clearButton.disabled = !enable;
        
        // Если есть кнопка сохранения в родительском окне
        if (settings.buttonClass) {
            const parentWindow = window.top || window;
            const saveButtons = parentWindow.document.querySelectorAll(settings.buttonClass);
            saveButtons.forEach(btn => btn.disabled = !enable);
        }
    }
    
    // Показ ошибки
    function showError(message) {
        if (progressBar) {
            progressBar.classList.add('d-none');
        }
        alert(message);
    }
    
    // Обработка успешного ответа
    function handleSuccessResponse(data) {
        // Скрываем прогресс-бар
        if (progressBar) {
            progressBar.classList.add('d-none');
        }
        
        console.log("Получен ответ от сервера:", data);
        
        // Для Excel файлов
        if (settings.fileType === 'excel') {
            if (data.status === 'success') {
                console.log("Успешная загрузка Excel файла, путь:", data.path);
                const parentWindow = window.top || window;
                const fileIdInput = parentWindow.document.querySelector(`input[name="${settings.fileIdField}"]`);
                if (fileIdInput) {
                    fileIdInput.value = data.path;
                    console.log("Установлено значение в поле:", fileIdInput.name, "=", data.path);
                } else {
                    console.error("Не найдено поле для установки пути к файлу:", settings.fileIdField);
                }
                if (typeof parentWindow.loadInstruction === 'function') {
                    parentWindow.loadInstruction(data.path);
                } else {
                    console.warn("В родительском окне нет функции loadInstruction");
                }
            } else {
                showError(data.message || data.messages || 'Ошибка при загрузке файла.');
            }
        } 
        // Для изображений
        else if (settings.fileType === 'image') {
            if ((data.resultCode === 0 || data.status === 'success') && settings.variableName) {
                console.log("Успешная загрузка изображения, URL:", data.url);
                const parentWindow = window.top || window;
                const inputElem = parentWindow.document.querySelector(`[name="${settings.variableName}"]`);
                const linkElem = parentWindow.document.querySelector(`.${settings.variableName}_a`);
                const imgElem = parentWindow.document.querySelector(`.${settings.variableName}_img`);
                
                if (inputElem) inputElem.value = data.url;
                if (linkElem) linkElem.href = data.url;
                if (imgElem) imgElem.src = data.url;
                console.log("Обновлены элементы DOM с URL изображения");
            } else {
                const errorMsg = data.message || data.messages || 'Ошибка при загрузке файла.';
                const parentWindow = window.top || window;
                const errorElem = parentWindow.document.querySelector(`.${settings.variableName}_err`);
                if (errorElem) {
                    errorElem.textContent = errorMsg;
                } else {
                    showError(errorMsg);
                }
            }
        }
        // Для PDF-файлов и других типов
        else if (settings.fileType === 'pdf') {
            if ((data.resultCode === 0 || data.status === 'success') && settings.variableName) {
                console.log("Успешная загрузка PDF, URL:", data.url);
                const parentWindow = window.top || window;
                const inputElem = parentWindow.document.querySelector(`[name="${settings.variableName}"]`);
                if (inputElem) {
                    inputElem.value = data.url;
                    console.log("Установлено значение в поле:", inputElem.name, "=", data.url);
                } else {
                    console.error("Не найдено поле для установки пути к файлу:", settings.variableName);
                }
                if (typeof parentWindow.loadInstruction === 'function') {
                    parentWindow.loadInstruction(data.url);
                } else if (typeof parentWindow.loadFileTemplate === 'function') {
                    // Для шаблонов файлов в registration
                    parentWindow.loadFileTemplate(data.url);
                } else {
                    console.warn("В родительском окне нет функции загрузки файла");
                }
            } else {
                showError(data.message || data.messages || 'Ошибка при загрузке файла.');
            }
        }
        // Для файлов любого типа (обобщенный обработчик)
        else if (settings.fileType === 'file') {
            if ((data.resultCode === 0 || data.status === 'success')) {
                console.log("Успешная загрузка файла, URL:", data.url || data.path);
                const fileUrl = data.url || data.path;
                const parentWindow = window.top || window;
                
                // Сначала проверяем, доступна ли функция loadFileTemplate
                if (typeof parentWindow.loadFileTemplate === 'function') {
                    parentWindow.loadFileTemplate(fileUrl);
                    console.log("Вызвана функция loadFileTemplate");
                    return;
                }
                
                // Обновляем поле с путем к файлу - ищем по ID, а не по переменной
                const inputElem = parentWindow.document.querySelector('#document_file');
                if (inputElem) {
                    inputElem.value = fileUrl;
                    console.log("Установлено значение в поле document_file =", fileUrl);
                } else {
                    console.warn("Не найдено поле document_file для установки пути к файлу");
                }
                
                // Вызываем функцию загрузки документа, если она определена
                if (typeof parentWindow.loadDocument === 'function') {
                    parentWindow.loadDocument(fileUrl);
                    console.log("Вызвана функция loadDocument");
                } else {
                    console.warn("В родительском окне не определена функция loadDocument");
                    
                    // Если функция не определена, пробуем обновить UI вручную
                    const filenameElem = parentWindow.document.querySelector('.document_filename');
                    
                    if (filenameElem) {
                        const filename = fileUrl.split('/').pop();
                        filenameElem.textContent = 'Файл: ' + filename;
                        filenameElem.classList.remove('text-muted');
                        filenameElem.classList.add('text-primary');
                        filenameElem.href = fileUrl;
                    }
                }
            } else {
                showError(data.message || data.messages || 'Ошибка при загрузке файла.');
            }
        }
        // Другие типы файлов
        else {
            if (typeof settings.onSuccess === 'function') {
                settings.onSuccess(data);
            }
        }
    }
    
    // Вспомогательные функции
    
    // Обновление информации в родительском окне
    function updateParentWindow(fileName) {
        const parentWindow = window.top || window;
        const instructionFilename = parentWindow.document.querySelector('.instruction_filename');
        const fileTemplateFilename = parentWindow.document.querySelector('.file_template_filename');
        
        if (instructionFilename) {
            if (fileName) {
                instructionFilename.textContent = 'Выбран файл: ' + fileName;
                instructionFilename.classList.remove('text-muted');
                instructionFilename.classList.add('text-primary');
            } else {
                instructionFilename.textContent = 'Файл не выбран';
                instructionFilename.classList.remove('text-primary');
                instructionFilename.classList.add('text-muted');
            }
        } else if (fileTemplateFilename) {
            if (fileName) {
                fileTemplateFilename.textContent = 'Выбран файл: ' + fileName;
                fileTemplateFilename.classList.remove('text-muted');
                fileTemplateFilename.classList.add('text-primary');
            } else {
                fileTemplateFilename.textContent = 'Файл не выбран';
                fileTemplateFilename.classList.remove('text-primary');
                fileTemplateFilename.classList.add('text-muted');
            }
        }
    }
    
    // Сброс поля ID файла
    function resetFileIdField() {
        if (settings.fileIdField) {
            const parentWindow = window.top || window;
            const fileIdInput = parentWindow.document.querySelector(`input[name="${settings.fileIdField}"]`);
            if (fileIdInput) fileIdInput.value = "";
        }
    }
    
    // Очистка превью изображения
    function clearImagePreview() {
        const parentWindow = window.top || window;
        const imgSelector = `.${settings.variableName}_img`;
        const linkSelector = `.${settings.variableName}_a`;
        
        const inputElem = parentWindow.document.querySelector(`[name="${settings.variableName}"]`);
        const linkElem = parentWindow.document.querySelector(linkSelector);
        const imgElem = parentWindow.document.querySelector(imgSelector);
        
        if (inputElem) inputElem.value = '';
        if (linkElem) linkElem.href = '/static/common/images/image-not-found.png';
        if (imgElem) imgElem.src = '/static/common/images/image-not-found.png';
    }
    
    // Обработка клика по кнопке сохранения
    function handleSaveButtonClick() {
        if (selectedFile) {
            uploadFile(selectedFile);
        } else {
            const fileTypeText = getFileTypeText(settings.fileType);
            alert(`Пожалуйста, выберите ${fileTypeText} перед сохранением.`);
        }
    }
    
    // Получение текста типа файла
    function getFileTypeText(fileType) {
        switch (fileType) {
            case 'excel': return 'Excel файл';
            case 'pdf': return 'PDF файл';
            case 'image': return 'изображение';
            default: return 'файл';
        }
    }
    
    // Экспортируем функции для доступа из родительского окна
    
    // Функция проверки наличия выбранного файла
    window.hasSelectedFile = function() {
        return selectedFile !== null;
    };
    
    // Функция загрузки выбранного файла с колбэком после завершения
    window.uploadSelectedFileAndThen = function(callback) {
        if (!selectedFile) {
            console.warn("Нет выбранного файла для загрузки");
            if (typeof callback === 'function') {
                callback();
            }
            return;
        }
        
        // Создаем копию оригинального обработчика успеха
        const originalSuccessHandler = handleSuccessResponse;
        
        // Переопределяем обработчик успеха, чтобы вызвать колбэк после успешной загрузки
        handleSuccessResponse = function(data) {
            // Вызываем оригинальный обработчик
            originalSuccessHandler(data);
            
            // Восстанавливаем оригинальный обработчик
            handleSuccessResponse = originalSuccessHandler;
            
            // Вызываем колбэк
            if (typeof callback === 'function') {
                console.log("Загрузка файла завершена, вызываем колбэк");
                callback();
            }
        };
        
        // Запускаем загрузку файла
        console.log("Запуск отложенной загрузки файла");
        uploadFile(selectedFile);
    };
} 