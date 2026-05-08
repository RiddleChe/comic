<script setup lang="ts">
defineProps<{
  columns: { key: string; label: string; nowrap?: boolean }[]
  rows: any[]
}>()
defineEmits<{ rowClick: [row: any] }>()
</script>

<template>
  <div class="table-wrap">
    <table>
      <thead>
        <tr>
          <th v-for="col in columns" :key="col.key">{{ col.label }}</th>
        </tr>
      </thead>
      <tbody>
        <tr
          v-for="(row, i) in rows" :key="i"
          :class="{ clickable: $attrs.onRowClick }"
          @click="$emit('rowClick', row)"
        >
          <td v-for="col in columns" :key="col.key" :class="{ nowrap: col.nowrap }">
            <slot :name="col.key" :row="row" :value="row[col.key]">
              {{ row[col.key] }}
            </slot>
          </td>
        </tr>
        <tr v-if="rows.length === 0">
          <td :colspan="columns.length" class="empty">НЕТ ДАННЫХ</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<style scoped>
.table-wrap { overflow-x: auto; }
table { width: 100%; border-collapse: collapse; font-family: 'Oswald', sans-serif; }
thead tr { background: var(--a-bk2); border-bottom: 3px solid var(--a-or); }
th {
  padding: 0.7rem 1rem; text-align: left;
  font-size: 0.62rem; letter-spacing: 2.5px; text-transform: uppercase;
  color: var(--a-or); font-weight: 600; white-space: nowrap;
}
td {
  padding: 0.75rem 1rem; font-size: 0.88rem;
  color: var(--a-wh); vertical-align: middle;
  border-bottom: 1px solid var(--a-border);
}
td.nowrap { white-space: nowrap; }
tr:nth-child(even) td { background: rgba(255,255,255,0.015); }
tr.clickable { cursor: pointer; }
tr.clickable:hover td { background: rgba(255,85,0,0.06); }
.empty { text-align: center; padding: 3rem; color: var(--a-muted); font-family: 'Barlow Condensed', sans-serif; font-size: 1.1rem; letter-spacing: 3px; }
</style>
