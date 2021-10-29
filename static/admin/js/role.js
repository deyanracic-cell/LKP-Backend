/**
 * Created by kashko.iu on 26.08.2021.
 */

$(document).ready(function() {
    makeChain( $('#permiss_group'), $('#permiss_group thead input[type=checkbox]')[0]);

    $('form[name="role"]').unbind('submit').submit(function(e){
       // Запрещаем стандартное поведение для кнопки submit
       e.preventDefault();
       if (!$(this).closest('form')[0].checkValidity()) {
          e.stopPropagation();
          alert('Введите корректные данные!');
           return false;
       }
       var params = $(this).kFormSubmitParam();
       params["permissions[]"] = $('#permiss_group').get_chk_id();
       params.disabled = checked_val("[name='disabled']");

       $.ajax({
            url: "/admin/roles/"+params.roleold,
            type: 'POST',
            data: params,
            cache: false,
            success: function (e) {
                if ('resultCode' in e && e['resultCode'] === 0 ) {
                    //if (close == 1){
                        window.location.href = '/admin/roles';
                    //}
                    //else{
                    //    alert('Данные пользователя успешно сохранены!');
                    //    $('#modal_phone_confirm').modal('hide');
                    //}
                } else {
                    if ('messages' in e )
                        alert(e['messages']);
                    else if ('result' in e)
                        alert(e.result['message']);

                }
            }
        });
    })
});
