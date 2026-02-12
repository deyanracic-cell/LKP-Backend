/**
 * Created by kashko.iu on 26.08.2021.
 */
$(document).ready(function () {
    $("body").on('click', 'a[href][href!="#"]:not([target="_blank"])', function (e) {
        var xhr = new XMLHttpRequest();
        var exportUrl = e.currentTarget.href;
        // Ждём завершения: неважно, успешного или нет
        xhr.onloadend = function () {
            if (xhr.status < 400) {
                document.write(xhr.responseText);
                window.history.pushState(null, null, 'responseURL' in xhr ? xhr.responseURL : exportUrl);
                document.close();
            } else {
                var obj = JSON.parse(xhr.responseText);
                var mes = ('error' in obj ? obj['error'] : xhr.responseText);
                alert(mes);
                return false;
            }
        };

        xhr.open('GET', exportUrl, false);
        xhr.send();
        return false;
    });
});
window.onpopstate = function (event) {
    location.reload();
};

$(function () {
    //получение значений checkbox
    $.fn.get_chk_id = function () {
        var $chks = $(this).find('tbody>tr>td>input:checkbox:checked');
        var arr = [];
        $chks.each(function () {
            arr.push(this.value);
        });
        return arr;
    };

    $.fn.kFormSubmitParam = function (O) {
        var O = $.extend({nullVal: 'None'}, O);
        var param = {};
        this.each(function () {
            if ($(this).is('form') || $(this).is('div')) {
                $(this).find('*[name]').each(function () {
                    var val = $(this).attr('data-val') ? $(this).attr('data-val') : $(this).val();
                    if (O.nullVal === false || val != O.nullVal) {
                        param[$(this).attr('name')] = val;
                    }
                });
            } else {
                var paramname = $(this).attr('name');
                if (paramname) {
                    var val = $(this).attr('data-val') ? $(this).attr('data-val') : $(this).val();
                    if (O.nullVal === false || val != O.nullVal) {
                        param[paramname] = val;
                    }
                }
            }
        });
        return param;
    };

    /**
     * связывает группу чекбоксов с одним, управляющим их состоянием
     */
    makeChain = function (groupOfCheckboxes, masterCheckbox) {
        if (groupOfCheckboxes.find("input[type=checkbox]:not(:checked)").length == 1) {
            masterCheckbox.checked = true;
        }

        groupOfCheckboxes = groupOfCheckboxes.find("input[type=checkbox]");
        masterCheckbox.onclick = function () {
            for (var x in groupOfCheckboxes) {
                groupOfCheckboxes[x].checked = masterCheckbox.checked
            }

        }
    };

    checked_val = function (o) {
        if ($(o).prop('checked')) {
            return 1;
        } else {
            return 0;
        }
    };
});
