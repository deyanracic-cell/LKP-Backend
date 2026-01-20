/**
 * Customer management form handler
 */

$(document).ready(function() {
    $('form[name="customer"]').unbind('submit').submit(function(e){
       e.preventDefault();
       
       if (!$(this).closest('form')[0].checkValidity()) {
          e.stopPropagation();
          alert('Введите корректные данные!');
          return false;
       }

       var params = $(this).kFormSubmitParam();

       $.ajax({
            url: "/admin/customers/" + params.customer_id,
            type: 'POST',
            data: params,
            cache: false,
            success: function (e) {
                if ('resultCode' in e && e['resultCode'] === 0 ) {
                    window.location.href = '/admin/customers';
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




