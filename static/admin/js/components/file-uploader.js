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
    const defaults = {
        selector: '.file-upload-container',
        acceptTypes: '*/*',
        uploadUrl: '/admin/upload_files/upload',
        fileIdField: '',
        variableName: '',
        autoUpload: false,
        buttonClass: '.save_file_button',
        fileType: 'file',
        onSuccess: null
    };

    // Слияние настроек по умолчанию и переданных пользователем
    const settings = Object.assign({}, defaults, options);
    
    // Получаем контейнер
    const container = $(settings.selector);
    if (!container.length) return;
    
    // Настраиваем обработчики событий
    
    // Клик по кнопке выбора файла
    container.find('.file-select-btn').on('click', function() {
        $(this).closest('.custom-file-container').find('input[type="file"]').click();
    });
    
    // Изменение файла
    container.find('input[type="file"]').on('change', function() {
        const file = this.files[0];
        if (!file) return;
        
        // Обновляем отображение имени файла
        const fileDisplay = $(this).closest('.custom-file-container').find('.file-name-display');
        if (fileDisplay.length) {
            fileDisplay.text(file.name);
        }
        
        // Обновляем информацию о выбранном файле в родительском окне
        const instructionFilename = $(window.top.document).find('.instruction_filename');
        if (instructionFilename.length) {
            instructionFilename.text('Выбран файл: ' + file.name)
                               .removeClass('text-muted')
                               .addClass('text-primary');
        }
        
        // Сохраняем файл для последующей загрузки
        container.data('selectedFile', file);
        
        // Сбрасываем значение скрытого поля
        if (settings.fileIdField) {
            const fileIdInput = parent.document.querySelector(`input[name="${settings.fileIdField}"]`);
            if (fileIdInput) fileIdInput.value = "";
        }
        
        // Автоматическая загрузка, если включена
        if (settings.autoUpload) {
            uploadFile(file);
        }
    });
    
    // Обработчик очистки формы
    container.find('.clear-form-btn').on('click', function() {
        const formElem = container.find('form')[0];
        if (formElem) formElem.reset();
        
        // Очищаем отображение имени файла
        const fileDisplay = container.find('.file-name-display');
        if (fileDisplay.length) {
            fileDisplay.text('Выберите файл');
        }
        
        // Очищаем информацию о файле в родительском окне
        const instructionFilename = $(window.top.document).find('.instruction_filename');
        if (instructionFilename.length) {
            instructionFilename.text('Файл не выбран')
                               .removeClass('text-primary')
                               .addClass('text-muted');
        }
        
        // Сбрасываем данные
        container.removeData('selectedFile');
        
        // Очищаем поля в родительском окне
        if (settings.fileIdField) {
            const fileIdInput = parent.document.querySelector(`input[name="${settings.fileIdField}"]`);
            if (fileIdInput) fileIdInput.value = "";
        }
        
        if (settings.fileType === 'image' && settings.variableName) {
            const imgSelector = `.${settings.variableName}_img`;
            const linkSelector = `.${settings.variableName}_a`;
            
            $(window.top.document).find(`[name="${settings.variableName}"]`).val('');
            $(window.top.document).find(linkSelector).attr('href', '/static/common/images/image-not-found.png');
            $(window.top.document).find(imgSelector).attr('src', '/static/common/images/image-not-found.png');
        }
    });
    
    // Ручная загрузка по кнопке
    if (!settings.autoUpload && settings.buttonClass) {
        $(window.top.document).on('click', settings.buttonClass, function() {
            const file = container.data('selectedFile');
            if (file) {
                uploadFile(file);
            } else {
                alert(`Пожалуйста, выберите ${getFileTypeText(settings.fileType)} перед сохранением.`);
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
        
        // AJAX запрос для загрузки файла
        $.ajax({
            url: settings.uploadUrl,
            type: 'POST',
            data: formData,
            contentType: false,
            processData: false,
            success: function(data) {
                handleSuccessResponse(data);
            },
            error: function(jqXHR) {
                if ('status' in jqXHR && jqXHR.status == 413) {
                    alert('Слишком большой файл!');
                } else {
                    alert('Произошла ошибка при загрузке файла. Пожалуйста, попробуйте еще раз.');
                }
            }
        });
    }
    
    // Обработка успешного ответа
    function handleSuccessResponse(data) {
        // Для Excel файлов
        if (settings.fileType === 'excel') {
            if (data.status === 'success') {
                const fileIdInput = parent.document.querySelector(`input[name="${settings.fileIdField}"]`);
                if (fileIdInput) fileIdInput.value = data.path;
                if (typeof parent.loadInstruction === 'function') {
                    parent.loadInstruction(data.path);
                }
            } else {
                alert(data.message || 'Ошибка при загрузке файла.');
            }
        }
        // Для изображений
        else if (settings.fileType === 'image') {
            if (data.resultCode === 0 && settings.variableName) {
                $(window.top.document).find(`[name="${settings.variableName}"]`).val(data.url);
                $(window.top.document).find(`.${settings.variableName}_a`).attr('href', data.url);
                $(window.top.document).find(`.${settings.variableName}_img`).attr('src', data.url);
            } else {
                $(window.top.document).find(`.${settings.variableName}_err`).text(data.messages || 'Ошибка при загрузке файла.');
            }
        }
        // Другие типы файлов
        else {
            if (typeof settings.onSuccess === 'function') {
                settings.onSuccess(data);
            }
        }
    }
    
    // Вспомогательная функция для получения текста типа файла
    function getFileTypeText(fileType) {
        switch (fileType) {
            case 'excel': return 'Excel файл';
            case 'pdf': return 'PDF файл';
            case 'image': return 'изображение';
            default: return 'файл';
        }
    }
} 