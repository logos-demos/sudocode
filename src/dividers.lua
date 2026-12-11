local number = 0

local function divider(bits)
    number = (number + 1) % 8

    return pandoc.RawBlock("latex", ("\\SudocodeRule{%d}{%d}{%d}"):format(table.unpack(bits)))
end

local function counted_divider()
    if FORMAT == "latex" then
        return divider({number // 4, number // 2 % 2, number % 2})
    end
end

local function ternary_divider(raw)
    if raw.format == "html" and raw.text:match('^<hr class="sudocode%-ternary%-divider"%s*/?>%s*$') then
        if FORMAT == "latex" then
            return divider({0, 1, 2})
        end
        return pandoc.HorizontalRule()
    end
end

return {{traverse = "topdown", HorizontalRule = counted_divider, RawBlock = ternary_divider}}
