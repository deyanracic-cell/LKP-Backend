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
        fileInput.click();
    });
    
    // Изменение файла
    fileInput.addEventListener('change', () => {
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
        // Так как кнопка может быть в родительском окне, используем делегирование событий
        document.addEventListener('click', (e) => {
            if (window.top === window) {
                // Если мы в главном окне
                const saveButton = e.target.closest(settings.buttonClass);
                if (saveButton) {
                    handleSaveButtonClick();
                }
            } else {
                // Если мы в iframe
                const parentWindow = window.top;
                if (parentWindow) {
                    parentWindow.document.addEventListener('click', (e) => {
                        const saveButton = e.target.closest(settings.buttonClass);
                        if (saveButton) {
                            handleSaveButtonClick();
                        }
                    });
                }
            }
        });
    }
    
    // Функция загрузки файла
    function uploadFile(file) {
        // Подготовка данных для отправки
        const formData = new FormData();
        formData.append('files', file);
        
        // Добавляем дополнительные параметры в зависимости от типа файла
        if (settings.fileType === 'excel' && settings.fileIdField) {
            formData.append('block_field', settings.fileIdField);
        }
        if (settings.fileType === 'image' && settings.variableName) {
            formData.append('variable_name', settings.variableName);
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
            }
        };
        
        xhr.onload = function() {
            // Включаем кнопки обратно
            toggleButtons(true);
            
            if (xhr.status === 200) {
                try {
                    const data = JSON.parse(xhr.responseText);
                    handleSuccessResponse(data);
                } catch (e) {
                    showError('Ошибка обработки ответа сервера');
                }
            } else if (xhr.status === 413) {
                showError('Слишком большой файл!');
            } else {
                showError('Ошибка при загрузке файла. Код: ' + xhr.status);
            }
        };
        
        xhr.onerror = function() {
            toggleButtons(true);
            showError('Ошибка соединения с сервером');
        };
        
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
        
        // Для Excel файлов
        if (settings.fileType === 'excel') {
            if (data.status === 'success') {
                const parentWindow = window.top || window;
                const fileIdInput = parentWindow.document.querySelector(`input[name="${settings.fileIdField}"]`);
                if (fileIdInput) fileIdInput.value = data.path;
                if (typeof parentWindow.loadInstruction === 'function') {
                    parentWindow.loadInstruction(data.path);
                }
            } else {
                showError(data.message || 'Ошибка при загрузке файла.');
            }
        } 
        // Для изображений
        else if (settings.fileType === 'image') {
            if (data.resultCode === 0 && settings.variableName) {
                const parentWindow = window.top || window;
                const inputElem = parentWindow.document.querySelector(`[name="${settings.variableName}"]`);
                const linkElem = parentWindow.document.querySelector(`.${settings.variableName}_a`);
                const imgElem = parentWindow.document.querySelector(`.${settings.variableName}_img`);
                
                if (inputElem) inputElem.value = data.url;
                if (linkElem) linkElem.href = data.url;
                if (imgElem) imgElem.src = data.url;
            } else {
                const parentWindow = window.top || window;
                const errorElem = parentWindow.document.querySelector(`.${settings.variableName}_err`);
                if (errorElem) {
                    errorElem.textContent = data.messages || 'Ошибка при загрузке файла.';
                } else {
                    showError(data.messages || 'Ошибка при загрузке файла.');
                }
            }
        }
        // Для PDF-файлов и других типов
        else if (settings.fileType === 'pdf') {
            if (data.resultCode === 0 && settings.variableName) {
                const parentWindow = window.top || window;
                const inputElem = parentWindow.document.querySelector(`[name="${settings.variableName}"]`);
                if (inputElem) inputElem.value = data.url;
            } else {
                showError(data.messages || 'Ошибка при загрузке файла.');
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
} 