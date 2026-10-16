    varNumber = 30;

    function colourPicker () {
      for (i=0; i<varNumber; i++)
        cp_init('color_var_'+(i+1));
    }

    function getEnabled() {

        var enabledVars=new Array();

        enabledVars[1]="<%getdb('logcfg','variable_1_enabled')%>";
        enabledVars[2]="<%getdb('logcfg','variable_2_enabled')%>";
        enabledVars[3]="<%getdb('logcfg','variable_3_enabled')%>";
        enabledVars[4]="<%getdb('logcfg','variable_4_enabled')%>";
        enabledVars[5]="<%getdb('logcfg','variable_5_enabled')%>";
        enabledVars[6]="<%getdb('logcfg','variable_6_enabled')%>";
        enabledVars[7]="<%getdb('logcfg','variable_7_enabled')%>";
        enabledVars[8]="<%getdb('logcfg','variable_8_enabled')%>";
        enabledVars[9]="<%getdb('logcfg','variable_9_enabled')%>";
        enabledVars[10]="<%getdb('logcfg','variable_10_enabled')%>";
        enabledVars[11]="<%getdb('logcfg','variable_11_enabled')%>";
        enabledVars[12]="<%getdb('logcfg','variable_12_enabled')%>";
        enabledVars[13]="<%getdb('logcfg','variable_13_enabled')%>";
        enabledVars[14]="<%getdb('logcfg','variable_14_enabled')%>";
        enabledVars[15]="<%getdb('logcfg','variable_15_enabled')%>";
        enabledVars[16]="<%getdb('logcfg','variable_16_enabled')%>";
        enabledVars[17]="<%getdb('logcfg','variable_17_enabled')%>";
        enabledVars[18]="<%getdb('logcfg','variable_18_enabled')%>";
        enabledVars[19]="<%getdb('logcfg','variable_19_enabled')%>";
        enabledVars[20]="<%getdb('logcfg','variable_20_enabled')%>";

        var nameVars=new Array();

        nameVars[1]="<%getdb('logcfg','variable_1_name')%>";
        nameVars[2]="<%getdb('logcfg','variable_2_name')%>";
        nameVars[3]="<%getdb('logcfg','variable_3_name')%>";
        nameVars[4]="<%getdb('logcfg','variable_4_name')%>";
        nameVars[5]="<%getdb('logcfg','variable_5_name')%>";
        nameVars[6]="<%getdb('logcfg','variable_6_name')%>";
        nameVars[7]="<%getdb('logcfg','variable_7_name')%>";
        nameVars[8]="<%getdb('logcfg','variable_8_name')%>";
        nameVars[9]="<%getdb('logcfg','variable_9_name')%>";
        nameVars[10]="<%getdb('logcfg','variable_10_name')%>";
        nameVars[11]="<%getdb('logcfg','variable_11_name')%>";
        nameVars[12]="<%getdb('logcfg','variable_12_name')%>";
        nameVars[13]="<%getdb('logcfg','variable_13_name')%>";
        nameVars[14]="<%getdb('logcfg','variable_14_name')%>";
        nameVars[15]="<%getdb('logcfg','variable_15_name')%>";
        nameVars[16]="<%getdb('logcfg','variable_16_name')%>";
        nameVars[17]="<%getdb('logcfg','variable_17_name')%>";
        nameVars[18]="<%getdb('logcfg','variable_18_name')%>";
        nameVars[19]="<%getdb('logcfg','variable_19_name')%>";
        nameVars[20]="<%getdb('logcfg','variable_20_name')%>";

        var indexVars=new Array();

        indexVars[1]="<%getdb('logcfg','variable_1_index')%>";
        indexVars[2]="<%getdb('logcfg','variable_2_index')%>";
        indexVars[3]="<%getdb('logcfg','variable_3_index')%>";
        indexVars[4]="<%getdb('logcfg','variable_4_index')%>";
        indexVars[5]="<%getdb('logcfg','variable_5_index')%>";
        indexVars[6]="<%getdb('logcfg','variable_6_index')%>";
        indexVars[7]="<%getdb('logcfg','variable_7_index')%>";
        indexVars[8]="<%getdb('logcfg','variable_8_index')%>";
        indexVars[9]="<%getdb('logcfg','variable_9_index')%>";
        indexVars[10]="<%getdb('logcfg','variable_10_index')%>";
        indexVars[11]="<%getdb('logcfg','variable_11_index')%>";
        indexVars[12]="<%getdb('logcfg','variable_12_index')%>";
        indexVars[13]="<%getdb('logcfg','variable_13_index')%>";
        indexVars[14]="<%getdb('logcfg','variable_14_index')%>";
        indexVars[15]="<%getdb('logcfg','variable_15_index')%>";
        indexVars[16]="<%getdb('logcfg','variable_16_index')%>";
        indexVars[17]="<%getdb('logcfg','variable_17_index')%>";
        indexVars[18]="<%getdb('logcfg','variable_18_index')%>";
        indexVars[19]="<%getdb('logcfg','variable_19_index')%>";
        indexVars[20]="<%getdb('logcfg','variable_20_index')%>";

        var textVars=new Array();

        textVars[1]="<%getdb('logcfg','variable_1_description')%>";
        textVars[2]="<%getdb('logcfg','variable_2_description')%>";
        textVars[3]="<%getdb('logcfg','variable_3_description')%>";
        textVars[4]="<%getdb('logcfg','variable_4_description')%>";
        textVars[5]="<%getdb('logcfg','variable_5_description')%>";
        textVars[6]="<%getdb('logcfg','variable_6_description')%>";
        textVars[7]="<%getdb('logcfg','variable_7_description')%>";
        textVars[8]="<%getdb('logcfg','variable_8_description')%>";
        textVars[9]="<%getdb('logcfg','variable_9_description')%>";
        textVars[10]="<%getdb('logcfg','variable_10_description')%>";
        textVars[11]="<%getdb('logcfg','variable_11_description')%>";
        textVars[12]="<%getdb('logcfg','variable_12_description')%>";
        textVars[13]="<%getdb('logcfg','variable_13_description')%>";
        textVars[14]="<%getdb('logcfg','variable_14_description')%>";
        textVars[15]="<%getdb('logcfg','variable_15_description')%>";
        textVars[16]="<%getdb('logcfg','variable_16_description')%>";
        textVars[17]="<%getdb('logcfg','variable_17_description')%>";
        textVars[18]="<%getdb('logcfg','variable_18_description')%>";
        textVars[19]="<%getdb('logcfg','variable_19_description')%>";
        textVars[20]="<%getdb('logcfg','variable_20_description')%>";

        var typeVars=new Array();

        typeVars[1]="<%getdb('logcfg','variable_1_type')%>";
        typeVars[2]="<%getdb('logcfg','variable_2_type')%>";
        typeVars[3]="<%getdb('logcfg','variable_3_type')%>";
        typeVars[4]="<%getdb('logcfg','variable_4_type')%>";
        typeVars[5]="<%getdb('logcfg','variable_5_type')%>";
        typeVars[6]="<%getdb('logcfg','variable_6_type')%>";
        typeVars[7]="<%getdb('logcfg','variable_7_type')%>";
        typeVars[8]="<%getdb('logcfg','variable_8_type')%>";
        typeVars[9]="<%getdb('logcfg','variable_9_type')%>";
        typeVars[10]="<%getdb('logcfg','variable_10_type')%>";
        typeVars[11]="<%getdb('logcfg','variable_11_type')%>";
        typeVars[12]="<%getdb('logcfg','variable_12_type')%>";
        typeVars[13]="<%getdb('logcfg','variable_13_type')%>";
        typeVars[14]="<%getdb('logcfg','variable_14_type')%>";
        typeVars[15]="<%getdb('logcfg','variable_15_type')%>";
        typeVars[16]="<%getdb('logcfg','variable_16_type')%>";
        typeVars[17]="<%getdb('logcfg','variable_17_type')%>";
        typeVars[18]="<%getdb('logcfg','variable_18_type')%>";
        typeVars[19]="<%getdb('logcfg','variable_19_type')%>";
        typeVars[20]="<%getdb('logcfg','variable_20_type')%>";

      for ( i=1; i<=varNumber; i++) {
        if ( enabledVars[i] == "0" || enabledVars[i] == "" ) {
          document.getElementById("en"+i+"a").checked=true;
          document.getElementById("en"+i+"b").checked=false;
          document.getElementById("type_var_"+i).disabled=true;
          document.getElementById("name_var_"+i).disabled=true;
          document.getElementById("index_var_"+i).disabled=true;
          document.getElementById("text_var_"+i).disabled=true;

        } else {
          document.getElementById("en"+i+"a").checked=false;
          document.getElementById("en"+i+"b").checked=true;
          document.getElementById("type_var_"+i).disabled=false;
          document.getElementById("name_var_"+i).disabled=false;
          document.getElementById("index_var_"+i).disabled=false;
          document.getElementById("text_var_"+i).disabled=false;

        }

        if ( indexVars[i] != "" ) document.getElementById("var"+i+"en"+indexVars[i]).selected=true;
        if ( textVars[i] != "" )  document.getElementById("text_var_"+i).value=textVars[i];
        if ( typeVars[i] != "" )  document.getElementById("type_var_"+i+"_"+typeVars[i]).selected=true;
        if ( nameVars[i] != "" )  document.getElementById("name_var_"+i).value=nameVars[i];
        }

        }

        function Check_EnVar(var_idx) {
          if (document.getElementById("en"+var_idx+"a").checked==true) {
            document.getElementById("type_var_"+var_idx).disabled=true;
            document.getElementById("index_var_"+var_idx).disabled=true;
            document.getElementById("text_var_"+var_idx).disabled=true;

          } else {
            document.getElementById("type_var_"+var_idx).disabled=false;
            document.getElementById("index_var_"+var_idx).disabled=false;
            document.getElementById("text_var_"+var_idx).disabled=false;
          }
        }

        function update() {
          alert('Please wait while pCOWeb is creating csv files.\n\nThis step will keep one minute\n\n');
        }

        function gencode(nvar,min,max) {
            for ( var row=min; row<=max; row++)
              document.write("<option value="+row+" id='var"+nvar+"en"+row+"'>"+row+"<\/option>");
        }

        function selectDig(index) {
          if (document.getElementById("type_var_"+index+"_0").selected == true)
            document.getElementById("group_var_"+index+"_0").selected = true;
          else
            document.getElementById("group_var_"+index+"_-").selected = true;
        }