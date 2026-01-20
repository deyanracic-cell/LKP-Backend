
$(document).ready(function() {
    makeChain( $('#service_group'), $('#service_group thead input[type=checkbox]')[0]);

    $('form[name="user"]').unbind('submit').submit(function(e){
       // Запрещаем стандартное поведение для кнопки submit
       e.preventDefault();
       if (!$(this).closest('form')[0].checkValidity()) {
          e.stopPropagation();
          alert('Enter valid data!');
           return false;
       }
       var params = $(this).kFormSubmitParam();

       params.not_use_phone = checked_val("#not_use_phone");
       params.main_user = checked_val("#main_user");
       params["services[]"] = $('#service_group input[type=checkbox]:checked').map(function() {
           return $(this).val();
       }).get();
       
       // Debug: выводим все параметры для отладки
       console.log("=== Отправка формы пользователя ===");
       console.log("  URL:", "/admin/users/"+params.loginold);
       console.log("  main_user:", params.main_user, typeof params.main_user);
       console.log("  services[]:", params["services[]"]);
       console.log("  Количество выбранных сервисов:", params["services[]"].length);
       console.log("  Все параметры:", params);

       $.ajax({
            url: "/admin/users/"+params.loginold,
            type: 'POST',
            data: params,
            traditional: true,
            cache: false,
            success: function (e, textStatus, xhr) {
                // Если backend вернул редирект (303), просто перенаправляем
                if (xhr.status === 200 || xhr.status === 303) {
                    window.location.href = '/admin/users';
                } else if ('resultCode' in e && e['resultCode'] === 0 ) {
                    window.location.href = '/admin/users';
                } else {
                    if ('messages' in e )
                        alert(e['messages']);
                    else if ('result' in e)
                        alert(e.result['message']);
                }
            },
            error: function(e) {
                if ('detail' in e.responseJSON){
                    alert(e.responseJSON.detail);
                }
                else if ('messages' in e.responseJSON){
                    alert(e.responseJSON.messages[0]);
                }
                else{
                    alert(e);
                }
            }
        });
    })
});
