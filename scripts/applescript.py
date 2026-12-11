SOURCE = """\
on run
    launchEditor({})
end run

on open theFiles
    launchEditor(theFiles)
end open

on launchEditor(theFiles)
    set editorPath to read (path to resource "editor-path.txt") as «class utf8»
    set shellCommand to quoted form of editorPath
    repeat with f in theFiles
        set shellCommand to shellCommand & " " & quoted form of POSIX path of f
    end repeat
    do shell script shellCommand & " </dev/null >/dev/null 2>&1 &"
end launchEditor
"""
