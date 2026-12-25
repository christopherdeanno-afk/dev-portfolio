-- Renders <div class="scene-break">glyph</div> appropriately per output format.
function Div(el)
  if not el.classes:includes('scene-break') then return nil end
  local glyph = pandoc.utils.stringify(el)
  if FORMAT:match('latex') then
    if glyph == '' then return pandoc.RawBlock('latex', '\\scenebreakblank') end
    return pandoc.RawBlock('latex', '\\scenebreak{' .. glyph .. '}')
  elseif FORMAT:match('docx') or FORMAT:match('odt') then
    return pandoc.Para({ pandoc.Str(glyph == '' and '' or glyph) })
  else
    return pandoc.RawBlock('html', '<p class="scene-break">' .. (glyph == '' and '&nbsp;' or glyph) .. '</p>')
  end
end
