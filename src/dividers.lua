local number = 0

local function divider(bits)
    number = (number + 1) % 8

    if FORMAT == "latex" then
        return pandoc.RawBlock("latex", ("\\SudocodeRule{%d}{%d}{%d}"):format(table.unpack(bits)))
    end

    local marks = pandoc.Inlines{}
    for _, bit in ipairs(bits) do
        marks:insert(pandoc.Span({}, pandoc.Attr("", {"bit-" .. bit})))
    end
    return pandoc.Div({pandoc.Plain(marks)}, pandoc.Attr("", {"sudocode-divider"}, {role = "separator"}))
end

local function counted_divider()
    return divider({number // 4, number // 2 % 2, number % 2})
end

local function ternary_divider(raw)
    if raw.format == "html" and raw.text:match('^<hr class="sudocode%-ternary%-divider"%s*/?>%s*$') then
        return divider({0, 1, 2})
    end
end

return {{traverse = "topdown", HorizontalRule = counted_divider, RawBlock = ternary_divider}}
