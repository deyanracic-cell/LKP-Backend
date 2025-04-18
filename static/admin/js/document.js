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