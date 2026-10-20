-- Paths are arguments, never interpolated into executable AppleScript.
-- Only open/close our copied document; do not activate or quit the application.
on run argv
    set inputFile to POSIX file (item 1 of argv)
    set outputFile to POSIX file (item 2 of argv)
    set timeoutSeconds to (item 3 of argv) as integer
    set copiedDocument to missing value
    tell application id "com.apple.iWork.Keynote"
        with timeout of timeoutSeconds seconds
            try
                set copiedDocument to open inputFile
                set slideCount to count of slides of copiedDocument
                set noteCount to 0
                set skippedCount to 0
                repeat with currentSlide in slides of copiedDocument
                    if skipped of currentSlide then set skippedCount to skippedCount + 1
                    if (presenter notes of currentSlide as text) is not "" then set noteCount to noteCount + 1
                end repeat
                export copiedDocument to outputFile as Microsoft PowerPoint
                close copiedDocument saving no
                set copiedDocument to missing value
                return (slideCount as text) & tab & (noteCount as text) & tab & (skippedCount as text)
            on error errorMessage number errorNumber
                if copiedDocument is not missing value then
                    try
                        close copiedDocument saving no
                    end try
                end if
                error errorMessage number errorNumber
            end try
        end timeout
    end tell
end run
