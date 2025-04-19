/**
 * Функция загрузки документа
 * @param {string} path - путь к файлу документа
 */
function loadDocument(path) {
    console.log("Loading document with path:", path);
    
    if (!path) {
        console.log("Path is empty, can't load document");
        // Если путь не указан, скрываем информацию о файле
        $('.document_filename').text('Файл не выбран').removeClass('text-primary').addClass('text-muted').attr('href', '').css('pointer-events', 'none');
        return;
    }
    
    // Записываем путь в скрытое поле формы
    $("#document_file").val(path);
    let extension = path.split('.').pop().toLowerCase();
    let fileType = '';
    
    if (extension === 'pdf') {
        fileType = 'pdf';
    } else if (['xlsx', 'xls'].includes(extension)) {
        fileType = 'excel';
    } else if (['jpg', 'jpeg', 'png'].includes(extension)) {
        fileType = 'image';
    } else if (['doc', 'docx'].includes(extension)) {
        fileType = 'word';
    } else if (['txt', 'csv'].includes(extension)) {
        fileType = 'text';
    }
    
    console.log("Determined file type:", fileType, "for extension:", extension);
    
    const filename = path.split('/').pop();
    
    // Настраиваем ссылку для скачивания в тексте информации о файле
    $('.document_filename').attr('href', path).css('pointer-events', 'auto');
    
    // Обновляем текст информации о файле
    if (fileType === 'pdf') {
        $('.document_filename').text('PDF файл: ' + filename);
    } else if (fileType === 'excel') {
        $('.document_filename').text('Excel файл: ' + filename);
    } else if (fileType === 'image') {
        $('.document_filename').text('Изображение: ' + filename);
    } else if (fileType === 'word') {
        $('.document_filename').text('Word файл: ' + filename);
    } else if (fileType === 'text') {
        $('.document_filename').text('Текстовый файл: ' + filename);
    } else {
        $('.document_filename').text('Файл: ' + filename);
    }
    
    // Сделаем текст синим, чтобы пользователь видел, что файл загружен
    $('.document_filename').removeClass('text-muted').addClass('text-primary');
} 

/**
 * Функция загрузки шаблона файла
 * @param {string} path - путь к файлу шаблона
 */
function loadFileTemplate(path) {
    console.log("Loading file template with path:", path);
    
    if (!path) {
        console.log("Path is empty, can't load file template");
        // Если путь не указан, скрываем элементы предпросмотра
        $('.file_template_pdf_frame').hide();
        $('.file_template_img').hide();
        $('.file_template_filename').text('Файл не выбран').removeClass('text-primary').addClass('text-muted').attr('href', '').css('pointer-events', 'none');
        return;
    }
    
    // Записываем путь в скрытое поле формы
    $("#file_template").val(path);
    
    // Расширение файла и его тип
    let extension = path.split('.').pop().toLowerCase();
    let fileType = '';
    
    if (extension === 'pdf') {
        fileType = 'pdf';
    } else if (['xlsx', 'xls'].includes(extension)) {
        fileType = 'excel';
    } else if (['jpg', 'jpeg', 'png'].includes(extension)) {
        fileType = 'image';
    }
    
    console.log("Determined file type:", fileType, "for extension:", extension);
    
    // Базовое имя файла
    const filename = path.split('/').pop();
    
    // Настраиваем ссылку для скачивания
    $('.file_template_filename').attr('href', path).css('pointer-events', 'auto');
    
    // Обновляем отображение в зависимости от типа файла
    if (fileType === 'pdf') {
        $('.file_template_pdf_frame').attr('src', path).show();
        $('.file_template_img').hide();
        $('.file_template_a').attr('href', path);
        $('.file_template_filename').text('PDF файл: ' + filename).removeClass('text-muted').addClass('text-primary');
    } else if (fileType === 'excel') {
        // Для Excel файлов просто показываем имя файла
        $('.file_template_pdf_frame').hide();
        $('.file_template_img').hide();
        $('.file_template_a').attr('href', path);
        $('.file_template_filename').text('Excel файл: ' + filename).removeClass('text-muted').addClass('text-primary');
    } else if (fileType === 'image') {
        // Для изображений показываем превью
        $('.file_template_pdf_frame').hide();
        $('.file_template_img').attr('src', path).show();
        $('.file_template_a').attr('href', path);
        $('.file_template_filename').text('Изображение: ' + filename).removeClass('text-muted').addClass('text-primary');
    } else {
        // Если тип файла не определен, скрываем элементы
        $('.file_template_pdf_frame').hide();
        $('.file_template_img').hide();
        $('.file_template_filename').text('Файл неизвестного типа: ' + filename).removeClass('text-primary').addClass('text-warning');
    }
} 