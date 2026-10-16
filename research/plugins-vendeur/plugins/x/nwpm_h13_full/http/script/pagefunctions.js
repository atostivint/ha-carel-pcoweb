//--display the active alarm in the "active alarms" table.
  var activeAlr=0;
  function viewAlr(obj,currVal){
    var val = parseInt(val);
    if (currVal!=1)
       document.getElementById(obj).style.display='none'; //--hide the alarm
    else
       activeAlr=activeAlr+1; //--calculate the active alarms
    }

//--print the string isTrue or isFalse depends from the "val" value
  function JSAssint(val,isFalse,isTrue){
    var val = parseInt(val);
    if (val!=1)
      document.write(isFalse);
    else
      document.write(isTrue);
  }

//--print the option in position "pos"
//--Call at the function: JSOptionsAssint(2, Array("The value is 0", "The value is 1", "The value is 2", "The value is 3", "The value is 4"));
  function JSOptionsAssint(pos,optionsLst){
  document.write(optionsLst[pos]);
  }

//--set the value of the comands depends from the "val" value
  function comandValue(obj,val){
    if (val!=1)
      document.getElementById(obj).value='1';
    else
      document.getElementById(obj).value='0';
  }

//--set the textBox at the click in the checkbox
  function changecheck(obj,txtBox){
    if (obj.checked==true)
      document.getElementById(txtBox).value='1';
    else
      document.getElementById(txtBox).value='0';
  }


  function setcheck(chkId,val){
    if (parseInt(val)!=1)
      document.getElementById(chkId).checked=false;
    else
      document.getElementById(chkId).checked=true;
  }