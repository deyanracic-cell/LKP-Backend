/**
 * Created by kashko.iu on 13.07.2021.
 */
$(document).ready(function() {
    $('.filter form')
        .find('input[name="card"]').unmask().mask("9999 9999 9999 9999").end()
        .find('input[name="phone"]').unmask().mask("+7 999 999 99 99").end()
    ;

    $('.filter form').unbind('submit').submit(function (e) {
        // Запрещаем стандартное поведение для кнопки submit
        e.preventDefault();
        $.blockUI && $.blockUI({message: 'Ищем пользователей', baseZ:10000});
        var params = {};
        params.login = $('input[name="login"]', this).val();
        params.phone = $('input[name="phone"]', this).val().replace(/[^\d]/g, ''); //в строке телефон  оставим только цифры
        params.email = $('input[name="email"]', this).val();
        params.name = $('input[name="name"]', this).val();
        params.card = $('input[name="card"]', this).val();
        $.ajax({
            //отправляем данные в body
            url: "/admin/users_search",
            type: "POST",
            data: params,
            cache: false,
            success: function (e) {

                $('#dtUsers tbody').empty();
                var html = trs_users_list(e);
                $('#dtUsers tbody').append(html);
                $.unblockUI && $.unblockUI();
            },
            error: function (e) {
                $.unblockUI && $.unblockUI();
                //alert(e.responseJSON.messages[0]);
                alert(e.responseJSON.detail);
            }
        });
    });

    $('.filter_btn_clean').unbind('click').click(function (e) {
        $('.filter form').find('input').val('');
        $('.filter form').trigger('submit');
    });
});
function trs_users_list(json){
    var html = '';
    var roles = rolelist();
    for (var i=0; i<json.data.length; i++){
        var data = json.data[i];
        html += tr_users_list(data.name, data.login, data.email, data.phone, data.roles, roles);
    }
    return html;
}

function rolelist(){
    var objectRole=null;
    $.ajax({
      url: "/admin/role_list",
      type: "GET",
      cache: false,
      success: function(object){
        objectRole = object;
      },
      async:false
    });
    return objectRole;
}

function tr_users_list(name, login, email, phone, roles, objroles){
    var html = '<tr>' +
        '<td>'+(name && name!="None" ? name : '')+'</td>' +
        '<td>'+login+'</td>' +
        '<td>'+(phone && phone!="None" ? phone : '')+'</td>' +
        '<td>'+(email && email!="None" ? email : '')+'</td>' +
        '<td>';
    if (roles && roles.length){
        for (var j=0; j<roles.length; j++){
            for (var k=0; k<objroles.length; k++){
                if(roles[j] == objroles[k].id){
                    html += objroles[k].name + '<br>';
                    break;
                }
            }
        }
    }
    html += '<td><a href="users/'+login+'" class="btn btn-primary btn-sm m-lg-1"><i class="icofont-edit-alt"></i></a>' +
        '<a href="user-delete/'+login+'" class="btn btn-danger btn-sm"><i class="icofont-ui-delete"></i></a></td>' +
        '</tr>';
    return html;
}