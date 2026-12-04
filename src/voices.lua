function Para(paragraph)
    local first = paragraph.content[1]
    if not first or first.t ~= "Str" then
        return
    end
    if first.text == "0:" then
        paragraph.content[1] = pandoc.RawInline("latex", "\\SudocodeVoiceZero{0:}")
    elseif first.text == "1:" then
        paragraph.content[1] = pandoc.RawInline("latex", "\\SudocodeVoiceOne{1:}")
    end
    return paragraph
end

function HorizontalRule()
    return pandoc.RawBlock("latex", "\\SudocodeRule")
end

function Math(math)
    if math.mathtype == "DisplayMath" then
        return pandoc.RawInline("latex", "\\[\\SudocodeDisplayMath{" .. math.text .. "}\\]")
    end
end
