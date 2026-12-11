local function line_break(inline)
    return inline.t == "LineBreak" or inline.t == "SoftBreak"
end

local function whitespace(inline)
    return inline.t == "Space" or line_break(inline)
end

local voice_macros = {
    ["0:"] = "SudocodeVoiceZero",
    ["1:"] = "SudocodeVoiceOne",
    ["2:"] = "SudocodeVoiceTwo",
}

local voice_colors = {
    ["sudocode-redactor"] = "SudocodeBlue",
    ["sudocode-voice-zero"] = "black",
    ["sudocode-voice-one"] = "SudocodeRed",
    ["sudocode-voice-two"] = "SudocodeBlue",
}

local function layout_paragraph(paragraph)
    local blocks = pandoc.Blocks{}
    local text = pandoc.Inlines{}
    local at_start = true

    -- Images and display math already break the line as their own blocks.
    local function flush_text()
        while #text > 0 and whitespace(text[#text]) do
            text:remove()
        end
        if #text > 0 then
            blocks:insert(pandoc[paragraph.t](text))
            text = pandoc.Inlines{}
        end
        at_start = true
    end

    local inline = paragraph.content
    local i = 1
    while i <= #inline do
        local item = inline[i]
        if item.t == "Image" then
            flush_text()
            blocks:insert(pandoc.RawBlock("latex", "\\begin{SudocodeFigure}"))
            local sized = item.attributes.width or item.attributes.height
            if sized then
                blocks:insert(pandoc.RawBlock("latex", "\\begin{SudocodeSizedFigure}"))
            end
            blocks:insert(pandoc.Plain{item})
            if sized then
                blocks:insert(pandoc.RawBlock("latex", "\\end{SudocodeSizedFigure}"))
            end
            local next_line = inline[i + 1]
            local caption = inline[i + 2]
            if next_line and line_break(next_line) and caption and caption.t == "Span"
                and caption.classes:includes("image-caption") then
                blocks:insert(pandoc.RawBlock("latex", "\\SudocodeFigureCaption"))
                blocks:insert(pandoc.Plain(caption.content))
                i = i + 2
            end
            blocks:insert(pandoc.RawBlock("latex", "\\end{SudocodeFigure}"))
        elseif item.t == "Math" and item.mathtype == "DisplayMath" then
            flush_text()
            blocks:insert(pandoc.Plain{item})
        elseif #text > 0 or not whitespace(item) then
            local voice = at_start and item.t == "Str" and voice_macros[item.text]
            if voice then
                item = pandoc.RawInline("latex", "\\" .. voice .. "{}")
            end
            at_start = line_break(item) or at_start and item.t == "Space"
            text:insert(item)
        end
        i = i + 1
    end
    flush_text()
    return blocks
end

local function format_code(block)
    if block.classes:includes("sudocode-shell-answer") then
        local prefix = block.text:match("^(.*%s)yes$")
        if prefix then
            prefix = prefix:gsub("[\\{}]", {["\\"] = "\\textbackslash{}", ["{"] = "\\{", ["}"] = "\\}"})
            local begin = [=[\begin{verbatim}[commandchars=\\\{\}]]=]
            return pandoc.RawBlock("latex", begin .. "\n" .. prefix
                .. "\\textcolor{SudocodeBlue}{yes}\n\\end{verbatim}")
        end
    end
    if block.classes:includes("image-transcript") then
        return {
            pandoc.RawBlock("latex", "\\begin{SudocodeTranscript}"),
            block,
            pandoc.RawBlock("latex", "\\end{SudocodeTranscript}")
        }
    end
end

local function format_math(math)
    if math.mathtype == "DisplayMath" then
        return pandoc.RawInline("latex", "\\[\\SudocodeDisplayMath{" .. math.text .. "}\\]")
    end
end

local function format_voice_color(element)
    for _, class in ipairs(element.classes) do
        local color = voice_colors[class]
        if color then
            if element.t == "Div" then
                element.content:insert(1, pandoc.RawBlock("latex",
                    "\\begingroup\\color{" .. color .. "}\\hypersetup{allcolors=" .. color .. "}"))
                element.content:insert(pandoc.RawBlock("latex", "\\par\\endgroup"))
                return element
            end
            local colored = pandoc.Inlines{pandoc.RawInline("latex", "\\textcolor{" .. color .. "}{")}
            colored:extend(element.content)
            colored:insert(pandoc.RawInline("latex", "}"))
            return colored
        end
    end
end

local function balance_table(table)
    local columns = table.colspecs
    -- Pipe-table padding can leave columns too narrow for even their headings.
    local minimum = math.min(0.17, 0.7 / #columns)
    local shortage = 0
    local available = 0
    for _, column in ipairs(columns) do
        local width = column[2]
        if not width then
            return
        end
        shortage = shortage + math.max(0, minimum - width)
        available = available + math.max(0, width - minimum)
    end
    if shortage == 0 or shortage > available then
        return
    end
    local remaining = 1 - shortage / available
    for i, column in ipairs(columns) do
        columns[i] = {column[1], minimum + remaining * math.max(0, column[2] - minimum)}
    end
    table.colspecs = columns
    return table
end

return {
    {Para = layout_paragraph, Plain = layout_paragraph, CodeBlock = format_code},
    {Math = format_math, Table = balance_table, Span = format_voice_color, Div = format_voice_color}
}
