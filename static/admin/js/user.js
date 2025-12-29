
$(document).ready(function() {
    makeChain( $('#role_group'), $('#role_group thead input[type=checkbox]')[0]);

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
       params["roles[]"] = $('#tblroles').get_chk_id();
       
       // Debug: выводим значение main_user для отладки
       console.log("Отправка формы пользователя:");
       console.log("  main_user значение:", params.main_user);
       console.log("  main_user тип:", typeof params.main_user);
       console.log("  checkbox checked:", $("#main_user").prop('checked'));

       $.ajax({
            url: "/admin/users/"+params.loginold,
            type: 'POST',
            data: params,
            cache: false,
            success: function (e) {
                if ('resultCode' in e && e['resultCode'] === 0 ) {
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
