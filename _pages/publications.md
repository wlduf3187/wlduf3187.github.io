---
layout: page
permalink: /publications/
title: publications
description: Journal articles, conference papers, theses, and manuscripts under review.
nav: true
nav_order: 1
---

<div class="publications">

<h2>Journal articles</h2>

{% bibliography --group_by none --query @article %}

<h2>Conference papers</h2>

{% bibliography --group_by none --query @inproceedings %}

<h2>Theses</h2>

{% bibliography --group_by none --query @phdthesis %}

{% bibliography --group_by none --query @mastersthesis %}

<h2>Manuscripts under review</h2>

<ul>
  {% for entry in site.data.cv.cv.sections["Manuscripts Under Review"] %}
  <li>{{ entry.bullet | markdownify | remove: '<p>' | remove: '</p>' }}</li>
  {% endfor %}
</ul>

</div>
