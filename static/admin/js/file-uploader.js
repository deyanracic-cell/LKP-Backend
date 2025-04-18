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

        // Инициализируем обработчики событий
        this.init();

        console.log('FileUploader инициализирован:', this.settings);
    }

    /**
     * Инициализация обработчиков событий
     */
    init() {
        this.selectButton.addEventListener('click', () => this.fileInput.click());
        this.fileInput.addEventListener('change', this.handleFileSelect);
        this.clearButton.addEventListener('click', this.handleClearForm);

        // Перехватываем отправку формы в родительском окне
        this.setupParentFormSubmitHandler();
    }

    /**
     * Обработка выбора файла
     */
    handleFileSelect() {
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

        // Сохраняем файл до отправки формы
        this.selectedFile = file;
        console.log('Файл выбран:', file.name);
    }

    /**
     * Обработка очистки формы
     */
    handleClearForm() {
        // Сбрасываем форму
        if (this.form) {
            this.form.reset();
        } else {
            this.fileInput.value = '';
        }

        // Очищаем отображение имени файла
        if (this.fileNameDisplay) {
            this.fileNameDisplay.textContent = 'Выберите файл';
        }

        // Сбрасываем данные
        this.selectedFile = null;

        // Очищаем поля в родительском окне
        this.updateParentWindow(null);

        console.log('Форма очищена');
    }

    /**
     * Настройка обработчика отправки родительской формы
     */
    setupParentFormSubmitHandler() {
        // Для iframe обрабатываем событие submit в родительском окне
        if (window.top !== window) {
            try {
                const parentWindow = window.top;
                // Находим форму родительского окна
                const parentForm = parentWindow.document.querySelector('form');
                
                if (parentForm) {
                    // Добавляем обработчик события submit
                    parentForm.addEventListener('submit', this.handleFormSubmit);
                    console.log('Обработчик отправки формы родительского окна установлен');
                }
            } catch (err) {
                console.error('Ошибка при настройке обработчиков событий в родительском окне:', err);
            }
        }
    }

    /**
     * Обработка отправки формы
     * @param {Event} e - Событие отправки формы
     */
    handleFormSubmit(e) {
        if (this.selectedFile) {
            // Если есть выбранный файл, отменяем стандартную отправку формы
            e.preventDefault();
            
            // Загружаем файл и затем отправляем форму
            this.uploadFile(this.selectedFile, () => {
                console.log('Файл успешно загружен, отправляем форму');
                // Используем setTimeout для гарантии последовательного выполнения
                setTimeout(() => {
                    e.target.submit();
                }, 100);
            });
            return false;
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
        }
        
        if (this.settings.entityType) {
            formData.append('entity_type', this.settings.entityType);
        }
        
        if (this.settings.variableName) {
            formData.append('variable_name', this.settings.variableName);
        }

        // Отправляем запрос
        fetch(this.settings.uploadUrl, {
            method: 'POST',
            body: formData
        })
        .then(response => {
            if (!response.ok) {
                throw new Error(`Ошибка HTTP: ${response.status}`);
            }
            return response.json();
        })
        .then(data => {
            console.log('Файл успешно загружен, ответ сервера:', data);
            
            // Обновляем данные в родительском окне
            this.updateParentWindow(data);
            
            // Вызываем callback, если он предоставлен
            if (typeof callback === 'function') {
                callback(data);
            }
        })
        .catch(error => {
            console.error('Ошибка при загрузке файла:', error);
            alert('Ошибка при загрузке файла: ' + error.message);
        });
    }

    /**
     * Обновление информации в родительском окне
     * @param {Object|null} data - Данные о загруженном файле или null при очистке
     */
    updateParentWindow(data) {
        if (window.top === window) return;

        try {
            const parentWindow = window.top;
            const fileUrl = data?.url || data?.path || '';
            const fieldId = this.settings.parentFieldId || `${this.settings.entityType}_file`;
            
            // Получаем элементы из родительского окна
            const fieldElement = parentWindow.document.getElementById(fieldId);
            
            // Обновляем значение поля ввода
            if (fieldElement) {
                fieldElement.value = fileUrl;
                console.log(`Обновлено значение поля ${fieldId}:`, fileUrl);
            }
            
            // Вызываем соответствующую функцию загрузки в родительском окне
            const loaderFunction = this.getLoaderFunction(parentWindow);
            if (loaderFunction && typeof parentWindow[loaderFunction] === 'function') {
                parentWindow[loaderFunction](fileUrl);
                console.log(`Вызвана функция ${loaderFunction} в родительском окне`);
            }
        } catch (err) {
            console.error('Ошибка при обновлении родительского окна:', err);
        }
    }

    /**
     * Получение имени функции загрузки в зависимости от типа сущности
     * @param {Window} parentWindow - Родительское окно
     * @returns {string} Имя функции загрузки
     */
    getLoaderFunction(parentWindow) {
        // Определяем функцию загрузки в зависимости от типа сущности
        switch (this.settings.entityType) {
            case 'instruction':
                return 'loadInstruction';
            case 'document':
                return 'loadDocument';
            default:
                // Проверяем наличие обеих функций и возвращаем доступную
                if (typeof parentWindow.loadDocument === 'function') {
                    return 'loadDocument';
                } else if (typeof parentWindow.loadInstruction === 'function') {
                    return 'loadInstruction';
                }
                return null;
        }
    }
}

/**
 * Инициализация загрузчика файлов
 * @param {Object} options - Параметры настройки
 */
function initFileUploader(options) {
    return new FileUploader(options);
}

// Экспортируем функцию для доступа из родительского окна
window.initFileUploader = initFileUploader; 