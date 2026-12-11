local function line_break(inline)
    return inline.t == "LineBreak" or inline.t == "SoftBreak"
end

local function whitespace(inline)
    return inline.t == "Space" or line_break(inline)
end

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
            if at_start and item.t == "Str" and item.text == "0:" then
                item = pandoc.RawInline("latex", "\\SudocodeVoiceZero{0:}")
            elseif at_start and item.t == "Str" and item.text == "1:" then
                item = pandoc.RawInline("latex", "\\SudocodeVoiceOne{1:}")
            end
            at_start = line_break(item) or at_start and item.t == "Space"
            text:insert(item)
        end
        i = i + 1
    end
    flush_text()
    return blocks
end

local function horizontal_rule()
    return pandoc.RawBlock("latex", "\\SudocodeRule")
end

local function format_code(block)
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

local function format_redactor(span)
    if span.classes:includes("sudocode-redactor") then
        local colored = pandoc.Inlines{pandoc.RawInline("latex", "\\textcolor{SudocodeBlue}{")}
        colored:extend(span.content)
        colored:insert(pandoc.RawInline("latex", "}"))
        return colored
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
    {Para = layout_paragraph, Plain = layout_paragraph, HorizontalRule = horizontal_rule, CodeBlock = format_code},
    {Math = format_math, Table = balance_table, Span = format_redactor}
}
