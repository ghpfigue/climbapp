<script setup lang="ts" generic="T extends { id: number }">
import { nextTick, ref, useId } from 'vue'
import { useI18n } from 'vue-i18n'

import { upsert } from '@/resources/types'

import ConfirmDelete from './ConfirmDelete.vue'

const props = defineProps<{
  title: string
  level: 2 | 3 | 4
  addLabel: string
  emptyText: string
  /** Nombre de cada entrada, para distinguir sus botones. */
  nameOf: (entry: T) => string
  remove: (id: number) => Promise<boolean>
}>()
const entries = defineModel<T[]>({ required: true })

const { t } = useI18n()
const id = useId()
/** Entrada en edición; `new` es el formulario de alta. */
const editing = ref<number | 'new' | null>(null)
const feedback = ref<'saved' | 'deleted' | null>(null)

// Al cerrar un formulario desaparece el control enfocado: el foco pasa a un lugar conocido.
async function focus(target: string): Promise<void> {
  await nextTick()
  document.getElementById(`${id}-${target}`)?.focus()
}

function open(target: number | 'new'): void {
  editing.value = target
  feedback.value = null
}

async function close(): Promise<void> {
  const target = editing.value
  editing.value = null
  await focus(target === 'new' ? 'add' : `edit-${target}`)
}

async function saved(entry: T): Promise<void> {
  entries.value = upsert(entries.value, entry)
  feedback.value = 'saved'
  await close()
}

async function removeEntry(entry: T): Promise<boolean> {
  feedback.value = null
  if (!(await props.remove(entry.id))) {
    return false
  }
  entries.value = entries.value.filter((current) => current.id !== entry.id)
  feedback.value = 'deleted'
  await focus('title')
  return true
}
</script>

<template>
  <section class="editable-list" :aria-labelledby="`${id}-title`">
    <component :is="`h${level}`" :id="`${id}-title`" class="editable-list__title" tabindex="-1">
      {{ title }}
    </component>
    <p role="status" :class="{ 'form-notice': feedback }">
      {{ feedback ? t(`resources.feedback.${feedback}`) : '' }}
    </p>

    <p v-if="!entries.length" class="card__body">{{ emptyText }}</p>
    <ul v-else class="editable-list__entries">
      <li v-for="entry in entries" :key="entry.id" class="editable-list__entry">
        <slot
          v-if="editing === entry.id"
          name="form"
          :entry="entry"
          :saved="saved"
          :cancel="close"
        />
        <template v-else>
          <slot name="entry" :entry="entry" />
          <div class="form-actions">
            <button
              :id="`${id}-edit-${entry.id}`"
              class="button button--secondary"
              type="button"
              :aria-label="t('resources.form.editFor', { name: nameOf(entry) })"
              @click="open(entry.id)"
            >
              {{ t('resources.form.edit') }}
            </button>
            <ConfirmDelete :name="nameOf(entry)" :action="() => removeEntry(entry)" />
          </div>
        </template>
      </li>
    </ul>

    <slot v-if="editing === 'new'" name="form" :entry="undefined" :saved="saved" :cancel="close" />
    <button v-else :id="`${id}-add`" class="button" type="button" @click="open('new')">
      {{ addLabel }}
    </button>
  </section>
</template>
