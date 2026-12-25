---
layout: page
title: projects
permalink: /projects/
description: Funded research projects.
nav: true
nav_order: 2
---

<!-- The entries come from the "Projects" section of _data/cv.yml. -->

{% for project in site.data.cv.cv.sections.Projects %}

<h3>{{ project.name }}</h3>
<p class="post-description">{{ project.start_date }} – {{ project.end_date }}</p>
<ul>
  {% for item in project.highlights %}
  <li>{{ item }}</li>
  {% endfor %}
</ul>
{% endfor %}
