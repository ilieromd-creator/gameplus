import re

with open('app/templates/profile.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Add the Tab Button
tab_btn = """        <button onclick="switchTab('turnee')" id="tab-btn-turnee" class="tab-btn custom-tab-btn" role="tab" aria-selected="false" aria-controls="tab-turnee" tabindex="-1">Tournaments &amp; Trophies</button>
        {% if current_user.is_authenticated and current_user.id == profile_user.id %}
        <button onclick="switchTab('inventory')" id="tab-btn-inventory" class="tab-btn custom-tab-btn" role="tab" aria-selected="false" aria-controls="tab-inventory" tabindex="-1">Cosmetice</button>
        {% endif %}"""
content = content.replace("""        <button onclick="switchTab('turnee')" id="tab-btn-turnee" class="tab-btn custom-tab-btn" role="tab" aria-selected="false" aria-controls="tab-turnee" tabindex="-1">Tournaments &amp; Trophies</button>""", tab_btn)

# 2. Add the Tab Content (before <!-- MECIURI TAB -->)
tab_content = """        <!-- INVENTORY TAB -->
        {% if current_user.is_authenticated and current_user.id == profile_user.id %}
        <div id="tab-inventory" style="display: none;" role="tabpanel" aria-labelledby="tab-btn-inventory" tabindex="0">
          <div class="sidebar-widget glow-card" style="margin-bottom: 25px; padding: 25px; border-radius: 20px;">
            <div style="font-size: 14px; font-weight: 900; color: white; margin-bottom: 15px; text-transform: uppercase;">
              <i class="fa-solid fa-box-open" style="color: var(--cyan);"></i> Inventarul Tău de Cosmetice
            </div>
            
            {% if purchased_items|length == 0 %}
              <div style="text-align: center; padding: 40px; background: rgba(15,15,20,0.5); border-radius: 20px; border: 1px solid rgba(255,255,255,0.05);">
                <i class="fa-solid fa-box-archive" style="font-size: 40px; color: rgba(255,255,255,0.2); margin-bottom: 15px;"></i>
                <h3 style="color: white; margin: 0;">Nu ai cosmetice cumpărate</h3>
                <p style="color: var(--text3); margin-top: 10px;">Vizitează magazinul pentru a cumpăra culori, bannere și altele!</p>
                <a href="{{ url_for('shop.index') }}" class="btn btn-primary" style="margin-top: 15px;">Mergi la Magazin</a>
              </div>
            {% else %}
              {% for cat in shop_categories %}
                {% set cat_items = [] %}
                {% for item_id in purchased_items %}
                  {% for s_item in shop_items %}
                    {% if s_item.id == item_id and s_item.type == cat.id %}
                      {% set _ = cat_items.append(s_item) %}
                    {% endif %}
                  {% endfor %}
                {% endfor %}

                {% if cat_items|length > 0 %}
                  <div style="margin-bottom: 30px;">
                    <h3 style="color: white; margin-top: 0; margin-bottom: 15px; border-bottom: 1px solid rgba(255,255,255,0.1); padding-bottom: 10px; font-size: 16px;">
                      <i class="fa-solid {{ cat.icon }}" style="color: var(--cyan);"></i> {{ cat.name }}
                    </h3>
                    <div style="display: grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); gap: 15px;">
                      {% for item in cat_items %}
                        <div style="background: rgba(15,15,20,0.8); border: 1px solid rgba(255,255,255,0.1); border-radius: 16px; padding: 15px; text-align: center; display: flex; flex-direction: column;">
                          <div style="width: 50px; height: 50px; border-radius: 12px; background: rgba(0,0,0,0.5); border: 1px solid rgba(255,255,255,0.1); display: flex; align-items: center; justify-content: center; font-size: 24px; color: {{ item.color }}; margin: 0 auto 10px;">
                            <i class="fa-solid {{ item.icon }}"></i>
                          </div>
                          <div style="color: white; font-weight: 800; font-size: 14px; margin-bottom: 5px;">{{ item.name }}</div>
                          
                          <div style="margin-top: auto; padding-top: 15px; display: flex; flex-direction: column; gap: 5px;">
                            {% set is_equipped = false %}
                            {% if item.type == 'profile_color' and current_user.profile_color == item.value %} {% set is_equipped = true %}
                            {% elif item.type == 'profile_font' and current_user.profile_font == item.value %} {% set is_equipped = true %}
                            {% elif item.type == 'site_font' and current_user.site_font == item.value %} {% set is_equipped = true %}
                            {% elif item.type == 'profile_animation' and current_user.profile_animation == item.value %} {% set is_equipped = true %}
                            {% elif item.type == 'profile_frame' and current_user.profile_frame == item.value %} {% set is_equipped = true %}
                            {% elif item.type == 'profile_banner_style' and current_user.profile_banner_style == item.value %} {% set is_equipped = true %}
                            {% elif item.type == 'banner_frame' and current_user.banner_frame == item.value %} {% set is_equipped = true %}
                            {% endif %}

                            {% if is_equipped %}
                              <button disabled class="btn btn-sm" style="width: 100%; border-radius: 100px; background: rgba(52, 211, 153, 0.2); color: #34d399; border: 1px solid rgba(52, 211, 153, 0.5);">Echipat</button>
                            {% else %}
                              <form method="POST" action="{{ url_for('shop.equip', item_id=item.id) }}">
                                <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
                                <button type="submit" class="btn btn-ghost-premium btn-sm" style="width: 100%; border-radius: 100px; padding: 5px;">Echipează</button>
                              </form>
                            {% endif %}
                            <form method="POST" action="{{ url_for('shop.unequip_item_action', item_id=item.id) }}">
                              <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
                              <button type="submit" class="btn btn-ghost btn-sm" style="width: 100%; border-radius: 100px; padding: 5px; color: var(--red); border-color: rgba(255,50,50,0.2);">Dezactivează</button>
                            </form>
                          </div>
                        </div>
                      {% endfor %}
                    </div>
                  </div>
                {% endif %}
              {% endfor %}
            {% endif %}
          </div>
        </div>
        {% endif %}

        <!-- MECIURI TAB -->"""
content = content.replace("<!-- MECIURI TAB -->", tab_content)

# 3. JS Array Update
content = content.replace("const tabs = ['meciuri', 'achievements', 'turnee', 'activitate'];", "const tabs = ['meciuri', 'achievements', 'turnee', 'activitate', 'inventory'];")

with open('app/templates/profile.html', 'w', encoding='utf-8') as f:
    f.write(content)
print("Profile template updated.")
