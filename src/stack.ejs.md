```{=html}
<ul class="list">
<% for (const item of items) { %>
  <li <%= metadataAttrs(item) %>>
    <a href="<%- item.href %>" class="listing-title"><%= item.name %></a> (<span class="listing-date"><%= item['date'] %><span>)<br/>
    <span class="listing-mission rounded-pill quarto-badge" style="background-color: dodgerblue;"><i class="bi bi-bookmark-star" aria-hidden="true"></i> <%= item['mission'] %></span> <span><%= item['description'] %><span><br\>
    {{< badge argo-core "CORE" >}}
  </li>
<% } %>
</ul>
```

[//]: # (<span class="badge rounded-pill quarto-badge " style="background-color: dodgerblue;"><i class="bi bi-bookmark-star" aria-hidden="true"></i> CORE</span>)