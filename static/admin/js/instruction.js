/**
 * Функция загрузки инструкции
 * @param {string} path - путь к файлу инструкции
 */
function loadInstruction(path) {
    console.log("Loading instruction with path:", path);
    
    if (!path) {
        console.log("Path is empty, can't load instruction");
        // Если путь не указан, скрываем элементы предпросмотра и кнопку скачивания
        $('.instruction_pdf_frame').hide();
        $('.instruction_img').hide();
        $('.instruction_filename').text('Файл не выбран').removeClass('text-primary').addClass('text-muted').attr('href', '').css('pointer-events', 'none');
        return;
    }
    
    // Записываем путь в скрытое поле формы
    $("#instruction").val(path);
    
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
    $('.instruction_filename').attr('href', path).css('pointer-events', 'auto');
    
    // Обновляем отображение в зависимости от типа файла
    if (fileType === 'pdf') {
        $('.instruction_pdf_frame').attr('src', path).show();
        $('.instruction_img').hide();
        $('.instruction_a').attr('href', path);
        $('.instruction_filename').text('PDF файл: ' + filename).removeClass('text-muted').addClass('text-primary');
    } else if (fileType === 'excel') {
        // Для Excel файлов просто показываем имя файла
        $('.instruction_pdf_frame').hide();
        $('.instruction_img').hide();
        $('.instruction_a').attr('href', path);
        $('.instruction_filename').text('Excel файл: ' + filename).removeClass('text-muted').addClass('text-primary');
    } else if (fileType === 'image') {
        // Для изображений показываем превью
        $('.instruction_pdf_frame').hide();
        $('.instruction_img').attr('src', path).show();
        $('.instruction_a').attr('href', path);
        $('.instruction_filename').text('Изображение: ' + filename).removeClass('text-muted').addClass('text-primary');
    } else {
        // Если тип файла не определен, скрываем элементы
        $('.instruction_pdf_frame').hide();
        $('.instruction_img').hide();
        $('.instruction_filename').text('Файл неизвестного типа: ' + filename).removeClass('text-primary').addClass('text-warning');
    }
}