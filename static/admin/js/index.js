$(document).ready(function() {

//    if (typeof window['makeChain'] == 'undefined'){
//    debugger
//      $('<script/>').attr('type', 'text/javascript').attr('src', '/static/js/base.js').appendTo($(document.body))
//    }
    if ($('#role_group').length)
        makeChain( $('#role_group'), $('#role_group input[type=checkbox][name=all]')[0]);
    if ($('#permissions_group').length)
        makeChain( $('#permissions_group'), $('#permissions_group input[type=checkbox][name=all]')[0]);


    $('form[name="role"]').unbind('submit').submit(function(e){
       // Запрещаем стандартное поведение для кнопки submit
       e.preventDefault();
       if (!$(this).closest('form')[0].checkValidity()) {
          e.stopPropagation();
           return false;
       }
       var permissions_id = $('#tblpermissions').get_chk_id();
       var name = $("[name='name']").val();
       var obj_id = $("[name='obj_id']").val();
       var disabled = checked_val("[name='disabled']");
       $.ajax({
                url: "/admin/roles/"+obj_id,
                type: 'POST',
                data: {
                    "permissions_id": permissions_id,
                    "name": name,
                    "disabled": disabled
                },
                cache: false,
                success: function (e) {
                    if (e['resultCode'] === 0) {
                        window.location.href = '/admin/roles';
                    } else {
                        alert(e['messages']);
                    }
                }
       });
    })
});