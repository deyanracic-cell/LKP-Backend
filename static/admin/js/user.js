/**
 * Created by kashko.iu on 26.08.2021.
 */

$(document).ready(function() {
    makeChain( $('#role_group'), $('#role_group thead input[type=checkbox]')[0]);
    //makeChain( $('#supplier_group'), $('#supplier_group thead input[type=checkbox]')[0]);
    //makeChain( $('#service_group'), $('#service_group thead input[type=checkbox]')[0]);

    $('form[name="user"]').unbind('submit').submit(function(e){
       // Запрещаем стандартное поведение для кнопки submit
       e.preventDefault();
       if (!$(this).closest('form')[0].checkValidity()) {
          e.stopPropagation();
          alert('Введите корректные данные!');
           return false;
       }
       var params = $(this).kFormSubmitParam();

       params.not_use_phone = checked_val("#not_use_phone");
       params["roles[]"] = $('#tblroles').get_chk_id();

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
