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

    // Модифицируем кнопку очистки, чтобы сохранять параметры сортировки
    $('.filter-column .btn-primary').click(function(e) {
        e.preventDefault();
        
        // Получаем текущие параметры сортировки из URL
        var urlParams = new URLSearchParams(window.location.search);
        var sortColumn = urlParams.get('sort_column');
        var sortDirection = urlParams.get('sort_direction');
        
        // Если есть параметры сортировки, сохраняем их
        var newUrl = '/admin/users';
        if (sortColumn && sortDirection) {
            newUrl += '?sort_column=' + sortColumn + '&sort_direction=' + sortDirection;
        }
        
        // Переходим на новый URL
        window.location.href = newUrl;
    });

    // Добавляем классы сортировки к заголовкам таблицы
    $('#dtUsers th').each(function(index) {
        if (index <= 3) { // Только для первых 4 колонок
            if (!$(this).hasClass('sorting') && !$(this).hasClass('sorting_asc') && !$(this).hasClass('sorting_desc')) {
                $(this).addClass('sorting');
            }
        }
    });

    // Привязываем обработчик клика к заголовкам таблицы для серверной сортировки
    $('#dtUsers th').click(function() {
        var columnIndex = $(this).index();
        // Проверяем, что колонка поддерживает сортировку (первые 4 колонки)
        if (columnIndex <= 3) {
            var columnName = '';
            
            // Определяем имя колонки по индексу
            switch (columnIndex) {
                case 0: columnName = 'name'; break;
                case 1: columnName = 'login'; break;
                case 2: columnName = 'phone'; break;
                case 3: columnName = 'email'; break;
                default: return;
            }
            
            // Определяем направление сортировки
            var direction = 'asc';
            if ($(this).hasClass('sorting_asc')) {
                direction = 'desc';
            }
            
            // Получаем текущие параметры из URL
            var urlParams = new URLSearchParams(window.location.search);
            
            // Сохраняем параметры фильтрации
            var login = urlParams.get('login') || '';
            var name = urlParams.get('name') || '';
            var email = urlParams.get('email') || '';
            var phone = urlParams.get('phone') || '';
            var role = urlParams.get('role') || '';
            var page = urlParams.get('page') || '1';
            var page_size = urlParams.get('page_size') || '50';
            
            // Формируем URL с новыми параметрами сортировки
            var newUrl = window.location.pathname + 
                '?login=' + encodeURIComponent(login) + 
                '&name=' + encodeURIComponent(name) + 
                '&email=' + encodeURIComponent(email) + 
                '&phone=' + encodeURIComponent(phone) + 
                '&role=' + encodeURIComponent(role) + 
                '&page=' + page + 
                '&page_size=' + page_size + 
                '&sort_column=' + columnName + 
                '&sort_direction=' + direction;
            
            // Перенаправляем на новый URL
            window.location.href = newUrl;
        }
    });

    // Инициализируем DataTables с отключенной клиентской сортировкой
    if ($.fn.DataTable) {
        var table = $('#dtUsers').DataTable({
            "paging": false,
            "searching": false,
            "ordering": false,
            "info": false,
            "scrollX": true,
            "scrollCollapse": true,
            "autoWidth": false,
            "language": {
                "emptyTable": " ",
                "zeroRecords": " "
            }
        });
    }
    
    // Перемещаем фильтры над соответствующими колонками
    function positionFilters() {
        var thElements = $('#dtUsers thead th');
        var filterInputs = $('#filterRow .filter-column');
        
        filterInputs.each(function(index) {
            var thWidth = $(thElements[index]).outerWidth();
            $(this).width(thWidth);
        });
    }
    
    // Выполняем позиционирование после загрузки страницы и при изменении размера окна
    $(window).on('load resize', positionFilters);
    
    // Обработчик модального окна удаления пользователя (с CorePortal)
    $('#deleteUserModal').on('show.bs.modal', function (event) {
        var button = $(event.relatedTarget);
        var userLogin = button.attr('data-user-login');
        var userName = button.attr('data-user-name');
        
        var modal = $(this);
        modal.find('#userNameToDelete').text(userName || userLogin);
        modal.find('#confirmDeleteBtn').attr('href', '/admin/user-delete/' + userLogin);
    });
    
    // Обработчик модального окна локального удаления пользователя (только MongoDB)
    $('#deleteUserLocalModal').on('show.bs.modal', function (event) {
        var button = $(event.relatedTarget);
        var userLogin = button.attr('data-user-login');
        var userName = button.attr('data-user-name');
        
        var modal = $(this);
        
        if (!userLogin || userLogin === 'undefined' || userLogin === '') {
            modal.find('#userNameToDeleteLocal').text('ОШИБКА: не удалось получить логин');
            return;
        }
        
        modal.find('#userNameToDeleteLocal').text(userName || userLogin);
        modal.find('#confirmDeleteLocalBtn').attr('href', '/admin/user-delete-local/' + userLogin);
    });
    
    // Обработчик клика на кнопку подтверждения локального удаления
    $(document).on('click', '#confirmDeleteLocalBtn', function(e) {
        var href = $(this).attr('href');
        
        if (href === '#' || !href || href === '') {
            e.preventDefault();
            alert('Ошибка: не установлен URL для удаления.');
            return false;
        }
    });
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