-- Adapt the vault's HTML to the XHTML required by EPUB readers.
function Span(span)
  if span.classes:includes("sudocode-redactor") then
    span.attributes.style = "color: #1c51a6"
    return span
  end
end

function RawInline(raw)
  if raw.format == "html" and raw.text == "<br>" then
    return pandoc.LineBreak()
  end
end

function RawBlock(raw)
  if raw.format ~= "html" then
    return
  end
  if raw.text:match("^<style[%s>]") or raw.text == "</video>" then
    return {}
  end
  if raw.text:match("^<video%s") then
    local url = raw.text:match(' src="([^"]+)"')
    if url then
      return pandoc.Para({pandoc.Link("Watch the video", url)})
    end
  end
end
