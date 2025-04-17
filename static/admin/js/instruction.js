
function loadInstruction(path){
   if (path && path !=''){
       var arr = path.split('.');
       var type = arr[arr.length-1];
       $('form')
            .find('a.instruction_a').attr('href',path).end()
           .find('input[name="instruction"]').val(path).end()
           .find('iframe.instruction_pdf').attr('src',get_url_pdf(path)).end();
   }
}