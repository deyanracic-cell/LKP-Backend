/**
 * Created by kashko.iu on 13.07.2021.
 */
$(document).ready(function() {
    window.onmessage = function (event) {
        if (event.data === "clear_form") {
            $("form[name=" + variable_name + "_upload_img] .clear_form").trigger("click");
        }
    };

    $('input[name=files]', 'form[name='+variable_name+'_upload_img]').unbind('change').change(function() {
        if ($(this).closest('form').find('.form-control[name="files"]').val() != ''){
            $('form[name='+variable_name+'_upload_img]').trigger('submit');
        }
    });

    $('form[name='+variable_name+'_upload_img]').unbind('submit').submit(function(e) {
       // Запрещаем стандартное поведение для кнопки submit
       e.preventDefault();
        var fl = $(this).find('[name=files]')[0].files;
        var data = new FormData();
        $.each(fl, function(i, file) {
            data.append('files', file);
        });
       $.ajax({
            url: "/admin/upload_files/upload_img/",
            type: 'POST',
            contentType: false,
            processData: false,
            data: data,
            cache: false,
            // функция успешного ответа сервера
            success: function (e, status, jqXHR) {
                if (e['resultCode'] === 0) {
                    $(window.top.document).find('[name="'+variable_name+'"]').val(e['url']);
                    $(window.top.document).find('.'+variable_name+'_a').attr('href',e['url']);
                    $(window.top.document).find('.'+variable_name+'_err').text('');
                    if (e['type'] == '.pdf'){
                        $(window.top.document).find('.'+variable_name+'_img').hide().attr('src','');
                        $(window.top.document).find('.'+variable_name+'_pdf').show().attr('src',get_url_pdf(e['url']));

                    }
                    else{
                        $(window.top.document).find('.'+variable_name+'_img').show().attr('src',e['url']);
                        $(window.top.document).find('.'+variable_name+'_pdf').hide().attr('src','');
                    }
                }
                else {
                    $(window.top.document).find('.'+variable_name+'_err').text(e['messages']);
                }
            },
            // функция ошибки ответа сервера
            error: function (jqXHR, status, errorThrown) {
                console.log('ОШИБКА AJAX запроса: ' + status, jqXHR);
            }

        });
        e.stopPropagation();

    });
    // Очистить
    $("form[name=" + variable_name + "_upload_img] .clear_form").unbind('click').click(function () {
        $(window.top.document).find('[name='+variable_name+']').val('');
        $(this).closest('form').find('.form-control[name="files"]').val('');
        $(window.top.document).find('.'+variable_name+'_a').attr('href', '/static/common/images/image-not-found.png');
        $(window.top.document).find('.'+variable_name+'_img').show().attr('src', '/static/common/images/image-not-found.png');
        $(window.top.document).find('.'+variable_name+'_pdf').hide().attr('src', '');
    });
});