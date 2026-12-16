<script setup lang="ts">
import { onMounted, onUnmounted, ref, watch, useId } from 'vue'
import { useData } from 'vitepress'

const props = defineProps<{ source: string }>()
const { isDark } = useData()
const svg = ref('')
const error = ref(false)
const id = 'chart-' + useId().replace(/\W/g, '')
let revision = 0

async function draw() {
  const current = ++revision
  try {
    const { default: mermaid } = await import('mermaid')
    if (current !== revision) return
    mermaid.initialize({
      startOnLoad: false,
      theme: isDark.value ? 'dark' : 'neutral',
      securityLevel: 'strict',
      fontFamily: 'sans-serif',
      flowchart: { htmlLabels: false, useMaxWidth: false, curve: 'basis' }
    })
    const result = await mermaid.render(id + '-' + current, props.source)
    if (current !== revision) return
    svg.value = result.svg
    error.value = false
  } catch (e) {
    if (current === revision) error.value = true
    console.error(e)
  }
}
onMounted(draw)
watch([isDark, () => props.source], draw)
onUnmounted(() => { revision++ })
</script>

<template>
  <figure class="diagram" tabindex="0" aria-label="流程图，可左右滚动">
    <div v-if="svg && !error" v-html="svg"></div>
    <template v-else>
      <figcaption v-if="error">图表加载失败，以下是 Mermaid 源码。</figcaption>
      <pre>{{ source }}</pre>
    </template>
  </figure>
</template>
