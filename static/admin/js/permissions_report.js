/**
 * Скрипт для работы с отчетом по правам пользователей
 */
$(document).ready(function() {

    // Обработка очистки формы фильтров
    $('.filter-buttons a').click(function(e) {
        // Очистка формы при нажатии на кнопку "Очистить"
        if ($(this).text().trim() === 'Очистить') {
            e.preventDefault();
            
            // Получаем текущие параметры сортировки из URL
            var urlParams = new URLSearchParams(window.location.search);
            var sortColumn = urlParams.get('sort_column');
            var sortDirection = urlParams.get('sort_direction');
            
            // Если есть параметры сортировки, сохраняем их
            var newUrl = `${window.SRV_PREFIX || ''}/admin/permissions_report`;
            if (sortColumn && sortDirection) {
                newUrl += '?sort_column=' + sortColumn + '&sort_direction=' + sortDirection;
            }
            
            // Переходим на новый URL
            window.location.href = newUrl;
        }
    });

    // Инициализация DataTable для локальной сортировки и поиска
    if ($.fn.DataTable) {
        var table = $('#permissionsTable').DataTable({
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
    
    // Подсказка для поля логинов
    $('#login').on('focus', function() {
        if (!$(this).data('has-tooltip')) {
            $(this).tooltip({
                title: 'Можно ввести несколько логинов через запятую, например: user1, user2, user3',
                placement: 'bottom',
                trigger: 'focus'
            }).data('has-tooltip', true);
        }
    });
    
    // Обработчик изменения типа показателей
    $('#display_type').on('change', function() {
        const selectedType = $(this).val();
        
        // Управление видимостью блоков копирования
        if (selectedType === 'services') {
            $('#services_copy_block').show();
            $('#roles_copy_block').hide();
        } else if (selectedType === 'roles') {
            $('#services_copy_block').hide();
            $('#roles_copy_block').show();
        } else {
            $('#services_copy_block').hide();
            $('#roles_copy_block').hide();
        }
    });
    
    // Обработчик изменения количества строк на странице
    $('#page_size').on('change', function() {
        // Автоматически отправляем форму при изменении page_size
        $(this).closest('form').submit();
    });
    
    // Добавляем классы сортировки к заголовкам таблицы, если они еще не добавлены
    var $userHeader = $('#userHeader');
    // Удаляем все классы сортировки перед их применением
    $userHeader.removeClass('sorting sorting_asc sorting_desc');
    
    // Применяем правильный класс в зависимости от состояния сортировки
    var urlParams = new URLSearchParams(window.location.search);
    var currentSortColumn = urlParams.get('sort_column');
    var currentSortDirection = urlParams.get('sort_direction');
    
    if (currentSortColumn === 'login') {
        $userHeader.addClass('sorting_' + currentSortDirection);
    } else {
        $userHeader.addClass('sorting');
    }
    
    // Прямой обработчик на заголовок с ID
    $('#userHeader').on('click', function(e) {
        // Определяем имя колонки
        var columnName = 'login';
        
        // Получаем текущие параметры из URL
        var urlParams = new URLSearchParams(window.location.search);
        var currentSortColumn = urlParams.get('sort_column');
        var currentSortDirection = urlParams.get('sort_direction');
        
        // Определяем направление сортировки
        var direction = 'asc';
        if (currentSortColumn === columnName && currentSortDirection === 'asc') {
            direction = 'desc';
        }
        
        // Сохраняем параметры фильтрации
        var login = urlParams.get('login') || '';
        var name = urlParams.get('name') || '';
        var role_id = urlParams.get('role_id') || '';
        var service_name = urlParams.get('service_name') || '';
        var display_type = urlParams.get('display_type') || 'permissions';
        var page = 1; // Сбрасываем страницу на первую при изменении сортировки
        var page_size = urlParams.get('page_size') || '50';
        
        // Формируем URL с новыми параметрами сортировки и сохранением фильтров
        var newUrl = `${window.SRV_PREFIX || ''}/admin/permissions_report` +
            '?login=' + encodeURIComponent(login) +
            '&name=' + encodeURIComponent(name) +
            '&role_id=' + encodeURIComponent(role_id) +
            '&service_name=' + encodeURIComponent(service_name) +
            '&display_type=' + display_type +
            '&page=' + page +
            '&page_size=' + page_size +
            '&sort_column=' + columnName +
            '&sort_direction=' + direction;
        
        // Перенаправляем на новый URL
        window.location.href = newUrl;
    });
    
    // Обработчик кнопки копирования сервисов
    $('#copy_services_btn').on('click', function() {
        const donorLogin = $('#donor_login').val().trim();
        if (!donorLogin) {
            showCopyStatus('Необходимо указать логин пользователя-донора', 'danger');
            return;
        }
        
        // Получаем текущие параметры фильтрации
        const login = $('#login').val();
        const name = $('#name').val();
        const roleId = $('#role_id').val();
        const serviceName = $('#service_name').val();
        const currentPage = new URLSearchParams(window.location.search).get('page') || 1;
        const pageSize = new URLSearchParams(window.location.search).get('page_size') || 50;
        
        // Формируем данные для отправки
        const data = {
            donor_login: donorLogin,
            filter: {
                login: login,
                name: name,
                role_id: roleId,
                service_name: serviceName,
                page: currentPage,
                page_size: pageSize
            }
        };
        
        // Отправляем запрос на сервер
        $.ajax({
            url: `${window.SRV_PREFIX || ''}/admin/api/copy_services`,
            type: 'POST',
            contentType: 'application/json',
            data: JSON.stringify(data),
            beforeSend: function() {
                $('#copy_services_btn').prop('disabled', true);
                showCopyStatus('Копирование сервисов...', 'info');
            },
            success: function(response) {
                showCopyStatus(`Сервисы успешно скопированы для ${response.updated_count} пользователей`, 'success');
                setTimeout(() => {
                    window.location.reload();
                }, 2000);
            },
            error: function(xhr) {
                let errorMsg = 'Ошибка при копировании сервисов';
                if (xhr.responseJSON && xhr.responseJSON.detail) {
                    errorMsg += ': ' + xhr.responseJSON.detail;
                }
                showCopyStatus(errorMsg, 'danger');
                $('#copy_services_btn').prop('disabled', false);
            }
        });
    });
    
    // Обработчик кнопки копирования ролей
    $('#copy_roles_btn').on('click', function() {
        const donorLogin = $('#donor_login_roles').val().trim();
        if (!donorLogin) {
            showCopyStatus('Необходимо указать логин пользователя-донора', 'danger');
            return;
        }
        
        // Получаем текущие параметры фильтрации
        const login = $('#login').val();
        const name = $('#name').val();
        const roleId = $('#role_id').val();
        const serviceName = $('#service_name').val();
        const currentPage = new URLSearchParams(window.location.search).get('page') || 1;
        const pageSize = new URLSearchParams(window.location.search).get('page_size') || 50;
        
        // Формируем данные для отправки
        const data = {
            donor_login: donorLogin,
            filter: {
                login: login,
                name: name,
                role_id: roleId,
                service_name: serviceName,
                page: currentPage,
                page_size: pageSize
            }
        };
        
        // Отправляем запрос на сервер
        $.ajax({
            url: `${window.SRV_PREFIX || ''}/admin/api/copy_roles`,
            type: 'POST',
            contentType: 'application/json',
            data: JSON.stringify(data),
            beforeSend: function() {
                $('#copy_roles_btn').prop('disabled', true);
                showCopyStatus('Копирование ролей...', 'info');
            },
            success: function(response) {
                showCopyStatus(`Роли успешно скопированы для ${response.updated_count} пользователей`, 'success');
                setTimeout(() => {
                    window.location.reload();
                }, 2000);
            },
            error: function(xhr) {
                let errorMsg = 'Ошибка при копировании ролей';
                if (xhr.responseJSON && xhr.responseJSON.detail) {
                    errorMsg += ': ' + xhr.responseJSON.detail;
                }
                showCopyStatus(errorMsg, 'danger');
                $('#copy_roles_btn').prop('disabled', false);
            }
        });
    });
    
    // Функция для отображения статуса операции
    function showCopyStatus(message, type) {
        const statusElement = $('#copy_status');
        statusElement.removeClass('d-none alert-success alert-danger alert-info alert-warning')
            .addClass(`alert-${type}`)
            .text(message)
            .show();
    }
    
    // Инициализация состояния при загрузке страницы
    $('#display_type').trigger('change');
});