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
        return header
    end
end

function Link(link)
    if link.classes:includes("print-jump") then
        local destination = link.target:sub(2)
        return {link, pandoc.RawInline("latex", "\\SudocodePageRef{" .. destination .. "}")}
    end
end

function Div(div)
    if div.classes:includes("directory-contents") then
        return pandoc.RawBlock("latex", "\\tableofcontents")
    end
    if div.classes:includes("pathname-index") then
        local entries = {"\\begin{SudocodePathIndex}"}
        div:walk{Link = function(link)
            local path = link.content[1].text
            local destination = link.target:sub(2)
            entries[#entries + 1] = "\\SudocodePathEntry{" .. destination .. "}{" .. display_path(path) .. "}"
        end}
        entries[#entries + 1] = "\\end{SudocodePathIndex}"
        return pandoc.RawBlock("latex", table.concat(entries, "\n"))
    end
end
