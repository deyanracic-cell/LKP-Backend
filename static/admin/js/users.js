/**
 * Created by kashko.iu on 13.07.2021.
 */
$(document).ready(function() {
    // Сохраняем маски для полей формы
    $('.filter form')
        .find('input[name="card"]').unmask().mask("9999 9999 9999 9999").end()
        .find('input[name="phone"]').unmask().mask("+7 999 999 99 99").end()
    ;
    
    // Нормализуем телефон перед отправкой формы
    $('.filter form').submit(function() {
        var phoneInput = $('input[name="phone"]', this);
        var phoneValue = phoneInput.val();
        if (phoneValue) {
            // Сохраняем только цифры для отправки на сервер
            var phoneDigits = phoneValue.replace(/[^\d]/g, '');
            if (phoneDigits) {
                phoneInput.val(phoneDigits);
            }
        }
        return true;
    });

    $('.filter_btn_clean').unbind('click').click(function (e) {
        $('.filter form').find('input').val('');
        $('.filter form').trigger('submit');
    });

    // Инициализация DataTable для локальной сортировки и поиска
    if ($.fn.DataTable) {
        var table = $('#dtUsers').DataTable({
            "paging": false,        // Отключаем встроенную пагинацию DataTables, т.к. используем серверную
            "searching": false,     // Отключаем поиск по таблице
            "ordering": false,      // Отключаем сортировку
            "info": false,          // Отключаем информацию о записях
            "scrollX": true,        // Горизонтальный скролл для мобильных
            "scrollCollapse": true, // Схлопывание скролла
            "autoWidth": false,     // Отключаем автоматическую ширину
            "language": {
                "emptyTable": " ",
                "zeroRecords": " "
            }
        });
        
        // Добавляем фиксированный заголовок, если есть соответствующее расширение
        if ($.fn.DataTable.FixedHeader) {
            new $.fn.DataTable.FixedHeader(table, {
                header: true,
                headerOffset: $('.sticky-top-controls').outerHeight()
            });
        }
    }
});

/**
 * Функция получения списка ролей
 * Нужна для работы с ролями
 */
function rolelist(){
    var objectRole = null;
    $.ajax({
        url: "/admin/role_list",
        type: "GET",
        cache: false,
        success: function(object){
            objectRole = object;
        },
        async: false
    });
    return objectRole;
}