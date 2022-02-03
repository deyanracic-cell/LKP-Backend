function error_result(e) {
    if ('detail' in e.responseJSON) {
        alert(e.responseJSON.detail);
    } else if ('messages' in e.responseJSON) {
        alert(e.responseJSON.messages[0]);
    } else {
        alert(e);
    }
}

function success_result(e) {
    if ('resultCode' in e && e['resultCode'] === 0) {
        window.location.href = '/admin/services';
    } else {
        if ('messages' in e)
            alert(e['messages']);
        else if ('result' in e)
            alert(e.result['message']);
    }
}

$(document).ready(function () {
    makeChain($('#roles_group'), $('#roles_group thead input[type=checkbox]')[0]);

    $('form[name="service"]').unbind('submit').submit(function (e) {
        e.preventDefault();
        if (!$(this).closest('form')[0].checkValidity()) {
            e.stopPropagation();
            alert('Введите корректные данные!');
            return false;
        }
        let params = $(this).kFormSubmitParam();
        params["roles"] = $('#roles_group').get_chk_id();
        $.ajax({
            url: `/admin/services`,
            type: 'POST',
            data: params,
            cache: false,
            success: success_result,
            error: error_result
        });
    })
});
