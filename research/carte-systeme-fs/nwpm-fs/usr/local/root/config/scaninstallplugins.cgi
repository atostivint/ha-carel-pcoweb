#!/bin/sh

tempdir="/initrd/tmp"

if [ "$QUERY_STRING" = "" ]; then
    #  Show the directory tree
    cat pw_plugins.inc.html
    tree=$(find /usr/local/root/http/ -type d -name install-plug\* -printf "%p|" 2>/dev/null)
    echo "<div style=\"padding: 10px; border: 0px; margin: 0px; font-weight: bold; color: #000000\">Install plugins</div>"
#    echo "<h1 style=\"text-align: center\">Installation scripts</h1>"
    p=${tree%%"|"*}
    tree=${tree#*"|"}
    if [ -z ${p} ]; then
	echo "<ul>"
        echo "	<li>No install scripts found</li>"
	echo "</ul>"
    else
	echo "<ul>"
        while [ "$p" != "" ]; do
        if [ -f $p/pluginname ]; then
		title=`cat $p/pluginname`
	else
		title=Plugin
	fi
        echo "	<li><a href=\"scaninstallplugins.cgi?plugin=$p\">Install plugin \"$title\"</a></li>"
        p=${tree%%"|"*}
        tree=${tree#*"|"}
        done
	echo "</ul>"
    fi
    list=$(find /usr/local/root/flash/ -type f -name uninstall\* -printf "%p|" 2>/dev/null)
    q=${list%%"|"*}
    list=${list#*"|"}
    if [ ! -z ${q} ]; then
        echo "<div style=\"padding: 10px; border: 0px; margin: 0px; font-weight: bold; color: #000000\">Uninstall plugins</div>"
        echo "<ul>"
        while [ "$q" != "" ]; do
        u=${q#*"uninstall-"}
	title=${u%*".sh"}
        echo "<li><a href=\"scaninstallplugins.cgi?uninstall=$q\">Uninstall plugin \"$title\"</a></li>"
        q=${list%%"|"*}
        list=${list#*"|"}
        done
	echo "</ul>"
    fi
    cat << __EOF__

</div>
</center>
<div id="back-bottom">
(C) Copyright 2003-2008 by Carel S.p.A., Brugine (PD) - Italy. All rights reserved. Contact: <a href="mailto:pcoweb@carel.com">pcoweb@carel.com</a>
</div>

</body>
</html>
__EOF__
fi

cmd=${QUERY_STRING%"="*}

if [ "$cmd" = "plugin" ]; then
    pluginpath="${QUERY_STRING#*"="}"
    cp -a $pluginpath $tempdir/install_plugin
    cp /usr/local/root/config/install-plugin.sh $tempdir/install_plugin/install.sh
    echo $pluginpath > $tempdir/install_plugin/dir_to_remove
    echo "installplugin" > /dev/httpsvc
    cat pw_result_wh_r.html | /usr/local/root/pcotagfilt
fi

if [ "$cmd" = "uninstall" ]; then
    script_uninstall="${QUERY_STRING#*"="}"
    cp -a $script_uninstall $tempdir/uninstall_script.sh
    echo $script_uninstall > $tempdir/uninstall_file_to_remove
    echo "uninstall_plugin" > /dev/httpsvc
    cat pw_result_wh_r.html | /usr/local/root/pcotagfilt
fi
exit 0
