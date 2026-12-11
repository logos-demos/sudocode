local number = 0

local function divider()
    local bits = {number // 4, number // 2 % 2, number % 2}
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

return {{traverse = "topdown", HorizontalRule = divider}}
