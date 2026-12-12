local function display_path(path)
    local escaped = path:gsub("[\\{}%%$#&_~%^]", {
        ["\\"] = "\\textbackslash{}", ["{"] = "\\{", ["}"] = "\\}",
        ["%"] = "\\%", ["$"] = "\\$", ["#"] = "\\#", ["&"] = "\\&",
        ["_"] = "\\_", ["~"] = "\\textasciitilde{}", ["^"] = "\\textasciicircum{}"
    })
    return "\\texttt{" .. escaped:gsub("/", "/\\allowbreak{}") .. "}"
end

function Header(header)
    if header.classes:includes("filepath") then
        local path = header.content[1].text
        -- Pandoc uses the non-raw text when it builds the PDF bookmark.
        header.content = {
            pandoc.RawInline("latex", "\\texorpdfstring{" .. display_path(path) .. "}{"),
            pandoc.Str(path),
            pandoc.RawInline("latex", "}")
        }
        if header.classes:includes("shared-page") then
            return {
                pandoc.RawBlock("latex", "\\begin{SudocodeSharedPage}"),
                header,
                pandoc.RawBlock("latex", "\\end{SudocodeSharedPage}")
            }
        end
        return header
    end
    if header.identifier == "file-index" then
        local title = pandoc.write(pandoc.Pandoc({pandoc.Plain(header.content)}), "latex"):gsub("%s+$", "")
        return {header, pandoc.RawBlock("latex", "\\chaptermark{" .. title .. "}")}
    end
end

function Link(link)
    if link.classes:includes("filepath") then
        link.content = {pandoc.RawInline("latex", display_path(link.content[1].text))}
        return link
    end
end

function Image(image)
    local print_source = image.attributes["data-print-source"]
    if print_source then
        image.src = print_source
        image.attributes["data-print-source"] = nil
        return image
    end
end

function Span(span)
    if span.classes:includes("sudocode-logo-text") then
        span.content:insert(1, pandoc.RawInline("latex", "{\\texorpdfstring{\\upshape\\SudocodeLogoText}{}"))
        span.content:insert(pandoc.RawInline("latex", "}"))
        return span.content
    end
    if span.classes:includes("group-symbol") then
        local font = span.classes:includes("group-koppa") and "\\SudocodeKoppaFont" or ""
        local grouped = pandoc.Inlines{pandoc.RawInline("latex", "{\\LARGE" .. font .. " ")}
        grouped:extend(span.content)
        grouped:insert(pandoc.RawInline("latex", "}"))
        return grouped
    end
end

function Div(div)
    if div.classes:includes("file-contents") then
        return pandoc.RawBlock("latex", "\\tableofcontents")
    end
    if div.classes:includes("sudocode-closing-dialogue") then
        div.content:insert(1, pandoc.RawBlock("latex", "\\begin{SudocodeClosingDialogue}"))
        div.content:insert(pandoc.RawBlock("latex", "\\end{SudocodeClosingDialogue}"))
        return div.content
    end
    if div.classes:includes("sudocode-closing-goto") then
        div.content:insert(1, pandoc.RawBlock("latex", "\\begin{SudocodeClosingGoto}"))
        div.content:insert(pandoc.RawBlock("latex", "\\end{SudocodeClosingGoto}"))
        return div.content
    end
    if div.classes:includes("sudocode-centered") then
        div.content:insert(1, pandoc.RawBlock("latex", "\\begingroup\\centering"))
        div.content:insert(pandoc.RawBlock("latex", "\\par\\endgroup"))
        return div.content
    end
    local entry
    if div.classes:includes("pathname-index") or div.classes:includes("directory-listing") then
        entry = "\\SudocodePathEntry"
    elseif div.classes:includes("file-index") then
        entry = "\\SudocodeFileEntry"
    end
    if entry then
        local entries = {}
        if div.classes:includes("directory-listing") then
            entries[#entries + 1] = "\\clearpage\\markboth{}{}\\thispagestyle{plain}"
        end
        entries[#entries + 1] = "\\begin{SudocodePathIndex}"
        div:walk{Link = function(link)
            local path = link.content[1].text
            local destination = link.target:sub(2)
            entries[#entries + 1] = entry .. "{" .. destination .. "}{" .. display_path(path) .. "}"
        end}
        entries[#entries + 1] = "\\end{SudocodePathIndex}"
        return pandoc.RawBlock("latex", table.concat(entries, "\n"))
    end
end
