-- Adapt the vault's HTML to the XHTML required by EPUB readers.
local assets = {}
local catalog = os.getenv("SUDOCODE_EPUB_IMAGES")
if catalog then
  local file = assert(io.open(catalog, "r"))
  assets = pandoc.json.decode(file:read("*a"))
  file:close()
end

local function raw_inline(raw)
  if raw.format == "html" and raw.text == "<br>" then
    return pandoc.LineBreak()
  end
end

local function inline_math(math)
  -- Keep this simple function at the text baseline in ebook readers.
  if math.mathtype == "InlineMath" and math.text == "E(x)" then
    return {
      pandoc.Emph("E"),
      pandoc.Str("("),
      pandoc.Emph("x"),
      pandoc.Str(")"),
    }
  end
end

local function raw_block(raw)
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

local function screen_image(image)
  image.attributes["data-print-source"] = nil
  local asset = assets[image.src]
  if asset and asset.src then
    image.src = asset.src
    if asset.alt and asset.alt ~= "" then
      image.caption = pandoc.Inlines{pandoc.Str(asset.alt)}
    end
  end
  return image
end

local function screen_code(block)
  if block.text:match("^; justabit%.asm\n") then
    block.text = block.text:gsub("\n([ \t]*)([^ \t;\n][^;\n]-)[ \t]+(;[^\n]*)",
      function(indent, instruction, comment)
        return "\n" .. indent .. comment .. "\n" .. indent .. instruction
      end)
    return block
  end

  if not block.classes:includes("sudocode-shell-answer") then
    return
  end
  local before, after = block.text:match("^(.*)yes(%s*)$")
  if not before or (before ~= "" and not before:match("%s$")) then
    return
  end

  -- XHTML normalizes CR to LF after Pandoc indents the template, preserving code indentation.
  local function escape_code(text)
    return text:gsub("[&<>\n]", { ["&"] = "&amp;", ["<"] = "&lt;", [">"] = "&gt;", ["\n"] = "&#13;" })
  end
  return pandoc.RawBlock("html", '<pre class="sh"><code>' .. escape_code(before)
    .. '<span class="sudocode-voice-two">yes</span>' .. escape_code(after) .. '</code></pre>')
end

local line_classes = {
  ["0:"] = "voice-zero",
  ["1:"] = "voice-one",
  ["2:"] = "voice-two",
  ["Goto:"] = "goto-label",
  ["Return:"] = "goto-label",
}

local function layout(paragraph)
  local result = pandoc.Blocks{}
  local text = pandoc.Inlines{}
  local at_line_start = true
  local function line_break(item)
    return item and (item.t == "LineBreak" or item.t == "SoftBreak")
  end
  local function flush()
    while line_break(text[#text]) do
      text:remove()
    end
    if #text > 0 then
      result:insert(pandoc[paragraph.t](text))
    end
    text = pandoc.Inlines{}
    at_line_start = true
  end

  local inlines = paragraph.content
  local i = 1
  while i <= #inlines do
    local item = inlines[i]
    if item.t == "Image" then
      flush()
      local caption = inlines[i + 2]
      if line_break(inlines[i + 1]) and caption and caption.t == "Span" and caption.classes:includes("image-caption") then
        i = i + 2
      else
        caption = nil
      end
      local asset = assets[item.src]
      if asset and asset.markdown then
        local blocks = pandoc.read(asset.markdown, "markdown").blocks
        if caption then
          blocks:insert(pandoc.Plain{caption})
        end
        result:insert(pandoc.Div(blocks, pandoc.Attr("", {"image-transcript"})))
      elseif caption then
        if #item.caption == 0 then
          item.caption = pandoc.Inlines{pandoc.Str(pandoc.utils.stringify(caption.content))}
        end
        result:insert(pandoc.Figure({pandoc.Plain{item}}, {long = {pandoc.Plain(caption.content)}}))
      else
        result:insert(pandoc.Figure({pandoc.Plain{item}}))
      end
    elseif #text > 0 or not line_break(item) then
      if at_line_start and item.t == "Str" and line_classes[item.text] then
        local label = {item}
        local digit = item.text:match("^([01]):$")
        if digit then
          label = {pandoc.Span({pandoc.Str(digit)}, pandoc.Attr("", {"voice-digit"})), pandoc.Str(":")}
        end
        item = pandoc.Span(label, pandoc.Attr("", {line_classes[item.text]}))
      end
      at_line_start = line_break(item)
      text:insert(item)
    end
    i = i + 1
  end
  flush()
  return result
end

local function directory_contents(doc)
  local directories = {}
  local entries = {}
  local directory
  for _, block in ipairs(doc.blocks) do
    if block.t == "Header" and block.classes:includes("filepath") then
      local path = pandoc.utils.stringify(block.content)
      local link = pandoc.Link(block.content, "#" .. block.identifier)
      if block.level == 1 then
        directory = nil
        if path:sub(-1) == "/" then
          directory = directories[path]
          if not directory then
            directory = pandoc.BulletList{}
            directories[path] = directory
            entries[#entries + 1] = {pandoc.Plain{link}, directory}
          end
        else
          entries[#entries + 1] = {pandoc.Plain{link}}
        end
      elseif block.level == 2 and directory then
        directory.content:insert({pandoc.Plain{link}})
      end
    end
  end

  return doc:walk{
    Div = function(div)
      if div.classes:includes("directory-contents") then
        div.content = {pandoc.Header(3, "Directories"), pandoc.BulletList(entries)}
        return div
      end
      if div.classes:includes("pathname-index") or div.classes:includes("directory-listing") then
        local paths = {}
        div:walk{Link = function(link) paths[#paths + 1] = {pandoc.Plain{link}} end}
        div.content = {pandoc.BulletList(paths)}
        return div
      end
    end,
    Table = function(data)
      return pandoc.Div({data}, pandoc.Attr("", {"table-wrap"}))
    end,
  }
end

return {
  {RawInline = raw_inline, RawBlock = raw_block, Image = screen_image, Math = inline_math, CodeBlock = screen_code},
  {Para = layout, Plain = layout},
  {Pandoc = directory_contents},
}
