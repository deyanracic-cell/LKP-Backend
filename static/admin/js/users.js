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
            "paging": false,
            "searching": false,
            "ordering": true,
            "info": false,
            "scrollX": true,
            "scrollCollapse": true,
            "autoWidth": false,
            "language": {
                "emptyTable": " ",
                "zeroRecords": " "
            },
            "columnDefs": [
                { "orderable": false, "targets": [4, 5] } // Отключаем сортировку для колонок ролей и действий
            ],
            "order": [], // Начальная сортировка
            "drawCallback": function(settings) {
                // Обновляем URL с параметрами сортировки
                var order = settings.oInstance.order();
                if (order.length > 0) {
                    var column = order[0][0];
                    var direction = order[0][1];
                    
                    // Получаем текущие параметры из URL
                    var urlParams = new URLSearchParams(window.location.search);
                    
                    // Обновляем параметры сортировки
                    urlParams.set('sort_column', column);
                    urlParams.set('sort_direction', direction);
                    
                    // Сохраняем текущую страницу
                    var currentPage = urlParams.get('page') || 1;
                    
                    // Формируем новый URL
                    var newUrl = window.location.pathname + '?' + urlParams.toString();
                    
                    // Перезагружаем страницу с новыми параметрами
                    window.location.href = newUrl;
                }
            }
        });
        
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